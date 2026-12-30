"""Generate images/terminology_ownership.svg for Chapter 20 (Terminology Patterns): who owns the translation.

Two laboratories label the same FFPE tissue differently; a lookup table gives both the same SNOMED CT code. Below, the
split in ownership: central (the standard), regional (the shared implementation) and local (the local codes and the
sign-off of the laboratory's own maps). Also used, as a PNG, for LinkedIn."""

import os
import shutil
import subprocess

TITLE = ("Who owns the translation: two laboratories' labels for the same tissue, one SNOMED CT code; "
         "central, regional and local ownership")


def cassette(x,y,label,lab,rot):
    holes="".join(f'<rect x="{30+i*34}" y="{100+j*26}" width="20" height="14" rx="3" fill="#b9573f"/>' for i in range(8) for j in range(3))
    return f'''<g transform="translate({x},{y}) rotate({rot} 160 95)"><rect x="6" y="10" width="320" height="190" rx="14" fill="#000" opacity=".12"/>
<rect width="320" height="190" rx="14" fill="#e58a6f"/><rect x="62" y="92" width="196" height="84" rx="26" fill="#f6e6cf"/>{holes}
<path d="M110 128q26-30 60-12t52 6q8 26-26 34t-62 2q-32-6-24-30z" fill="#a8324a" opacity=".85"/>
<rect x="16" y="14" width="288" height="66" rx="6" fill="#fffaf0"/><text x="160" y="58" text-anchor="middle" font-family="Menlo, Consolas, monospace" font-weight="700" font-size="36" fill="#1c2b39">{label}</text></g>
<text x="{x+160}" y="{y+232}" text-anchor="middle" font-size="28" fill="#4c5b68">{lab}</text>'''
def band(y,who,what,sub,c):
    return f'''<rect x="60" y="{y}" width="1080" height="142" rx="12" fill="#fff"/><path d="M72 {y}h228v142h-228a12 12 0 0 1-12-12v-118a12 12 0 0 1 12-12z" fill="{c}"/>
<text x="180" y="{y+84}" text-anchor="middle" font-size="38" font-weight="700" fill="#fff">{who}</text>
<text x="332" y="{y+62}" font-size="37" font-weight="700" fill="#1c2b39">{what}</text><text x="332" y="{y+108}" font-size="30" fill="#4c5b68">{sub}</text>'''
arrow=lambda d:f'<path d="{d}" fill="none" stroke="#1c2b39" stroke-width="5" marker-end="url(#a)"/>'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1200" font-family="Helvetica, Arial, sans-serif"><title>{TITLE}</title>
<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#1c2b39"/></marker></defs>
<rect width="1200" height="1200" fill="#e9eef0"/>
<text x="60" y="98" font-size="58" font-weight="700" fill="#1c2b39">Same tissue, two labels.</text>
<text x="60" y="164" font-size="58" font-weight="700" fill="#b0432b">Who owns the translation?</text>
{cassette(60,212,"FFPET","Lab A",-2)}{cassette(60,462,"TISSUE-FFPE","Lab B",2)}
{arrow("M400 310C440 310 440 400 478 420")}{arrow("M400 556C440 556 440 480 478 462")}
<rect x="490" y="330" width="280" height="222" rx="12" fill="#fff" stroke="#1c2b39" stroke-width="4"/><path d="M490 392h280M490 472h280M690 392v160" stroke="#1c2b39" stroke-width="3"/>
<text x="630" y="373" text-anchor="middle" font-size="32" font-weight="700" fill="#1c2b39">Lookup table</text>
<text x="506" y="441" font-family="Menlo, Consolas, monospace" font-size="24" fill="#1c2b39">FFPET</text><text x="506" y="521" font-family="Menlo, Consolas, monospace" font-size="24" fill="#1c2b39">TISSUE-FFPE</text>
<path d="M710 432l14 14 26-30M710 512l14 14 26-30" fill="none" stroke="#2b7a5b" stroke-width="7" stroke-linecap="round"/>
{arrow("M778 441h42")}
<rect x="832" y="342" width="308" height="198" rx="12" fill="#1c2b39"/><text x="986" y="392" text-anchor="middle" font-size="30" fill="#c9d6de">SNOMED CT</text>
<text x="986" y="452" text-anchor="middle" font-family="Menlo, Consolas, monospace" font-weight="700" font-size="46" fill="#fff">441652008</text><text x="986" y="505" text-anchor="middle" font-size="30" fill="#c9d6de">FFPE tissue</text>
{band(724,"Central","The standard","Which codes, ConceptMap, supplier conformance","#1f4e79")}
{band(880,"Regional","The shared implementation","Close enough to know the labs, big enough to do it once","#2b7a5b")}
{band(1036,"Local","The local codes","And sign-off of the lab's own maps","#b0432b")}
</svg>'''


def write(svg_text, name="terminology_ownership"):
    images = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
    path = os.path.join(images, name + ".svg")
    with open(path, "w") as f:
        f.write(svg_text)
    print("wrote", path)
    if shutil.which("rsvg-convert"):
        png = os.path.join(images, name + ".png")
        subprocess.run(["rsvg-convert", "-w", "1600", path, "-o", png], check=True)
        print("wrote", png)
    else:
        print("rsvg-convert not found: PNG not regenerated")


if __name__ == "__main__":
    write(svg)
