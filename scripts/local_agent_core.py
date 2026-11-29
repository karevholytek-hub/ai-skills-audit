"""Offline retrieval and qualified model selection; no network or external actions."""
import math
import re
import sqlite3


def vector(values):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError('nonempty vector required')
    if any(type(x) not in (int, float) or not math.isfinite(x) for x in values):
        raise ValueError('invalid vector')
    norm = math.hypot(*values)
    if not math.isfinite(norm) or norm == 0:
        raise ValueError('invalid vector norm')
    return tuple(x / norm for x in values)


class LocalIndex:
    """One trusted project per instance; in-memory, immutable snapshot."""

    def __init__(self, scope, rows, embedding_id=None):
        if not isinstance(scope, str) or not scope.strip():
            raise ValueError('scope required')
        self.scope = scope
        self.embedding_id = embedding_id
        self.db = sqlite3.connect(':memory:')
        self.db.execute('CREATE VIRTUAL TABLE docs USING fts5(body)')
        self.rows, self.vectors = {}, {}
        dimension = None
        try:
            for row in rows:
                if row.get('scope') != scope:
                    raise ValueError('scope mismatch')
                for key in ('id', 'source', 'locator', 'revision', 'text'):
                    if not isinstance(row.get(key), str) or not row[key].strip():
                        raise ValueError('missing provenance: ' + key)
                if row['id'] in self.rows:
                    raise ValueError('duplicate id')
                v = row.get('embedding')
                if v is not None:
                    if not isinstance(embedding_id, str) or not embedding_id.strip():
                        raise ValueError('embedding model required')
                    v = vector(v)
                    if dimension is not None and dimension != len(v):
                        raise ValueError('embedding dimension mismatch')
                    dimension = len(v)
                n = len(self.rows) + 1
                self.rows[row['id']] = (n, {k: row[k] for k in ('id', 'source', 'locator', 'revision', 'text', 'scope')})
                self.db.execute('INSERT INTO docs(rowid,body) VALUES (?,?)', (n, row['text']))
                if v is not None:
                    self.vectors[n] = v
            self.dimension = dimension
            self.by_number = {n: row for n, row in self.rows.values()}
        except Exception:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def search(self, query, *, limit=5, exact_id=None, embedding=None, embedding_id=None):
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError('limit must be 1..100')
        if not isinstance(query, str) or len(query) > 4000:
            raise ValueError('invalid query')
        if exact_id is not None:
            if not isinstance(exact_id, str):
                raise ValueError('invalid exact id')
            match = self.rows.get(exact_id)
            return [dict(match[1])] if match else []
        terms = re.findall(r'[^\W_]+', query, flags=re.UNICODE)[:64]
        if not terms and embedding is None:
            return []
        ranks = []
        if terms:
            expression = ' OR '.join('"' + term + '"' for term in dict.fromkeys(terms))
            ranks.append([n for n, in self.db.execute('SELECT rowid FROM docs WHERE docs MATCH ? ORDER BY bm25(docs), rowid LIMIT 100', (expression,))])
        if embedding is not None:
            if embedding_id != self.embedding_id or self.dimension is None:
                raise ValueError('embedding model mismatch or unavailable')
            q = vector(embedding)
            if len(q) != self.dimension:
                raise ValueError('embedding dimension mismatch')
            scores = [(sum(a*b for a,b in zip(q, v)), n) for n,v in self.vectors.items()]
            ranks.append([n for score,n in sorted(scores, key=lambda x: (-x[0], x[1]))[:100]])
        fused = {}
        for ranking in ranks:
            for rank, n in enumerate(ranking, 1):
                fused[n] = fused.get(n, 0) + 1/(60+rank)
        return [dict(self.by_number[n], rrf=score) for n,score in sorted(fused.items(), key=lambda x: (-x[1], x[0]))[:limit]]


def select_model(models, *, capability, data_class, ram_mib, vram_mib, context, allow_cloud=False):
    """Only tested profiles, with explicit policy and capacity; no invocation."""
    if any(type(x) is not int or x < 0 for x in (ram_mib, vram_mib, context)) or context == 0:
        raise ValueError('invalid capacity')
    eligible = []
    for m in models:
        if m.get('qualified') is not True or not isinstance(m.get('evidence'), str) or not m['evidence'].strip():
            continue
        if m.get('kind') not in ('local', 'cloud'):
            continue
        if m['kind'] == 'cloud' and allow_cloud is not True:
            continue
        if any(not isinstance(m.get(k), (list, tuple)) for k in ('capabilities', 'data_classes')):
            continue
        if capability not in m['capabilities'] or data_class not in m['data_classes']:
            continue
        if not isinstance(m.get('id'), str) or not m['id'].strip():
            continue
        if any(type(m.get(k)) is not int or m[k] < 0 for k in ('ram_mib', 'vram_mib', 'context', 'priority')):
            continue
        if m['context'] < context or (m['kind'] == 'local' and (m['ram_mib'] > ram_mib or m['vram_mib'] > vram_mib)):
            continue
        eligible.append(m)
    if not eligible:
        return None
    return min(eligible, key=lambda m: (m['kind'] != 'local', m['priority'], m['id']))['id']
