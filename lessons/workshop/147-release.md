# Release engineering

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 147 Artifact manifests

Detect changed and missing files using a trusted reference manifest. A digest alone cannot authenticate its publisher.

    >>> from hashlib import sha256
    >>> expected = {k:sha256(v).digest() for k,v in {'app':b'v1','docs':b'guide'}.items()}
    >>> actual = {'app':b'v2'}
    >>> sorted(k for k,v in expected.items() if k not in actual or sha256(actual[k]).digest()!=v)
    ['app', 'docs']

## 148 Compatibility gates

Compare required consumer fields with a candidate schema. Additional fields are tolerated by this illustrative reader.

    >>> required = {'id','amount'}
    >>> [required <= set(schema) for schema in [('id','amount','memo'),('id','total')]]
    [True, False]

## 149 Canary rollback

Require a minimum sample count before comparing an error rate with a threshold. Decide whether equality should stop rollout.

    >>> def gate(errors,total):
    ...     if total<100:
    ...         return 'hold'
    ...     return 'rollback' if errors*100>total else 'advance'
    >>> [gate(e,t) for e,t in [(0,20),(1,100),(2,100)]]
    ['hold', 'advance', 'rollback']

## 150 Revision-specific acceptance

Ignore results from stale commits and treat missing checks as pending. Simulate a later passing check on the requested revision.

    >>> runs = [('old','security','pass'),('new','tests','pass'),('new','security','pending')]
    >>> required = {'tests','security','review'}
    >>> passed = {name for rev,name,status in runs if rev=='new' and status=='pass'}
    >>> sorted(required-passed)
    ['review', 'security']
