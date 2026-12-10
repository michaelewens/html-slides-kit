#!/usr/bin/env python3
"""Add running-outline SECTION SLIDES (.so-*) to a deck built from this kit.

Each section slide shows the section name large on the left and the full agenda
on the right, with the current section marked. Use it as a library:

    import sys; sys.path.insert(0, "scripts")
    from add_section_slides import *
    h = open("deck.html").read()
    sections = ["Motivation", "Data", "Results"]
    h = add_so_css(h)
    h = insert_before(h, ftitle_is("First data slide title"), "Data", sections)
    open("deck.html", "w").write(h)

Set the footer to match your deck before building slides:

    import add_section_slides as ass
    ass.FOOT_WORDMARK = "My University"
    ass.FOOT_CENTER = "My Course · Fall 2026"

This file is a library, not a command: running it directly only prints this help."""
import re, sys

FOOT_WORDMARK = "Your University"
FOOT_CENTER = "Course Name · Term"
def _foot():   # built at call time, so changes to FOOT_WORDMARK / FOOT_CENTER apply
    return ('    <div class="rule"></div><div class="wm">' + FOOT_WORDMARK + '</div>\n'
            '    <div class="ctr">' + FOOT_CENTER + '</div><div class="pg"></div>\n'
            '  </section>')

SO_CSS_TMPL='''    .so-wrap{{ display:flex; align-items:center; height:100%; }}
    .so-left{{ flex:0 0 60%; text-align:center; padding:0 56px; }}
    .so-title{{ font-size:84px; font-weight:900; color:var(--accent); line-height:1.05; }}
    .so-sub{{ font-size:34px; color:var(--gray); margin-top:22px; line-height:1.3; }}
    .so-rule{{ width:2px; align-self:stretch; background:{rule}; margin:70px 0; }}
    .so-list{{ flex:1; padding-left:64px; }}
    .so-cur{{ font-size:38px; font-weight:700; color:var(--accent); margin:22px 0; padding-left:46px; text-indent:-46px; }}
    .so-cur::before{{ content:"\\25B6"; color:var(--accent); margin-right:20px; font-size:30px; }}
    .so-oth{{ font-size:34px; color:var(--gray); margin:22px 0; padding-left:46px; text-indent:-46px; }}
    .so-oth::before{{ content:"\\25A0"; color:var(--gray); margin-right:22px; font-size:22px; vertical-align:middle; }}
'''

def so_slide(cur, sections):
    items="\n".join(
        (f'          <div class="so-cur">{s}</div>' if s==cur else f'          <div class="so-oth">{s}</div>')
        for s in sections)
    return ('<section class="slide chrome">\n    <div class="pad">\n      <div class="so-wrap">\n'
            '        <div class="so-left">\n'
            f'          <div class="so-title">{cur}</div>\n          <div class="so-sub"></div>\n'
            '        </div>\n        <div class="so-rule"></div>\n        <div class="so-list">\n'
            f'{items}\n        </div>\n      </div>\n    </div>\n' + _foot())

def add_so_css(h):
    if re.search(r'\.so-wrap\s*\{', h):  # already has it
        return h
    rule='var(--lightgray)' if '--lightgray' in h else '#d4d8e0'
    return h.replace('</style>', SO_CSS_TMPL.format(rule=rule)+'  </style>', 1)

def convert_dtitle(h, dtitle, cur, sections):
    pat=re.compile(r'<section\b(?:(?!</section>).)*?<div class="d-title">'+re.escape(dtitle)+r'</div>(?:(?!</section>).)*?</section>', re.S)
    m=pat.search(h); assert m, f"d-title divider {dtitle!r} not found"
    block=m.group(0); assert h.count(block)==1
    return h.replace(block, so_slide(cur, sections), 1)

def insert_before(h, finder, cur, sections):
    """finder(section_str)->bool ; insert a section slide before the first matching section."""
    secs=[s for s in re.split(r'(?=<section\b)',h) if s.lstrip().startswith("<section")]
    for s in secs:
        if finder(s):
            body=re.match(r'(.*?</section>)',s,re.S).group(1); assert h.count(body)==1
            return h.replace(body, so_slide(cur,sections)+"\n\n  "+body, 1)
    raise AssertionError("insert anchor not found")

def ftitle_is(t):
    def f(s):
        m=re.search(r'class="ftitle"[^>]*>(.*?)</h2>',s,re.S)
        return bool(m and t in re.sub('<[^>]+>','',m.group(1)))
    return f
def kick_is(t):
    return lambda s: f'<div class="kick">{t}</div>' in s


if __name__ == "__main__":
    print(__doc__)
