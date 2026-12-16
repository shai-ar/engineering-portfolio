# Defensive application boundaries

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 102 Object ownership

Check tenant, subject and scope together. Try a matching owner in a different tenant.

    >>> from lab.appsec import Principal, authorize_object
    >>> p = Principal('a','reader',frozenset({'read'}))
    >>> [authorize_object(p,dict(tenant=t,owner='reader'),'read') for t in ('a','b')]
    [True, False]

Binding each record to both principal and tenant limits cross-account access. This local policy trusts the caller to validate identity.

    >>> authorize_object(p,dict(tenant='a',owner='reader'),'write')
    False


## 103 HTML text output

Encode markup before inserting untrusted text into an HTML text node. Other contexts need their own encoders.

    >>> from lab.appsec import render_text
    >>> render_text('<note>R&D</note>')
    '&lt;note&gt;R&amp;D&lt;/note&gt;'

Output encoding is local to the rendering boundary. It adds characters and cannot sanitize scripts. Verify that raw delimiters do not survive.

    >>> '<' in render_text('<note>')
    False


## 104 Destination policy

Compare an approved HTTPS origin with a different port and scheme. This is a string policy only and makes no requests.

    >>> from lab.appsec import allowed_destination
    >>> [allowed_destination(url,{'example.test'}) for url in ('https://example.test','https://example.test:444','http://example.test')]
    [True, False, False]

An exact allowlist is simple to audit but cannot validate DNS resolution. Reject a host with a similar suffix.

    >>> allowed_destination('https://other.example.test',{'example.test'})
    False


## 105 Log minimization

Redact an illustrative authorization value before logging. Verify a second pass leaves the result unchanged.

    >>> from lab.appsec import redact
    >>> line = redact('Bearer synthetic')
    >>> line, redact(line)==line
    ('Bearer [REDACTED]', True)

Pattern redaction is inexpensive and leaves ordinary text intact but misses other credential formats. Never rely on it as the only data control.

    >>> 'synthetic' in line
    False


## 106 Finding aggregation

Collapse repeated scanner entries while preserving priority order. Compare separate rules on the same line.

    >>> from lab.findings import normalize
    >>> a = dict(ruleId='A', level='note')
    >>> b = dict(ruleId='B', level='error')
    >>> [(x['rule'],x['priority']) for x in normalize({'runs':[{'results':[a,b,a]}]})]
    [('B', 'high'), ('A', 'low')]

Fingerprinting reduces duplicate triage at the risk of grouping unrelated entries with missing locations. Unrecognized severities must remain unclassified for review.

    >>> normalize({'runs':[{'results':[dict(ruleId='C',level='other')]}]})[0]['priority']
    'review'
