# -*- coding: utf-8 -*-
"""Day 2 deck: Canvassing the PSU (compact segment protocol), in the style of the Day 1 decks.
Usage: python _build/build_canvassing_pptx.py <training_folder> <template.pptx> <out.pptx>
Scenario slides embed the English MP4s from 07_Videos (if present) with a still of the final state as poster."""
import copy
import os
import pathlib
import subprocess
import sys
import tempfile

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT, TEMPLATE, OUT = sys.argv[1:4]
FONT = 'Century Gothic'
BLUE, GREY, DARK, INK = RGBColor(0x02, 0x88, 0xD1), RGBColor(0x5E, 0x6F, 0x7C), RGBColor(0x01, 0x57, 0x9B), RGBColor(0, 0, 0)
GREEN, RED, AMBER = RGBColor(0x2E, 0x7D, 0x32), RGBColor(0xC6, 0x28, 0x28), RGBColor(0xB2, 0x6A, 0x00)
CARD, OKBG, BADBG, AMBG = RGBColor(0xF2, 0xF4, 0xF6), RGBColor(0xE8, 0xF5, 0xE9), RGBColor(0xFD, 0xEC, 0xEC), RGBColor(0xFF, 0xF4, 0xE0)
FOOT = 'UNIKIN  |  DRC Vaccination Coverage Survey  |  Sankuru Province'
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
DEMO = pathlib.Path(ROOT, '04_Segment_protocol_demo', 'segment_protocol_demo.html').resolve().as_uri()
VID = os.path.join(ROOT, '07_Videos')
STILL = os.path.abspath(os.path.join(ROOT, '07_Videos', 'stills'))
os.makedirs(STILL, exist_ok=True)

prs = Presentation(TEMPLATE)
ids = prs.slides._sldIdLst
for sid in list(ids)[1:]:          # keep the title slide (team names), drop the rest
    prs.part.drop_rel(sid.get(qn('r:id')))
    ids.remove(sid)
LAYOUT = prs.slides[0].slide_layout


def tb(slide, x, y, w, h, text='', size=20, bold=False, color=INK, align=None, anchor=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    if anchor:
        tf.vertical_anchor = anchor
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if align:
            p.alignment = align
        r = p.add_run()
        r.text = ln
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), bold, color
    return box


def bullets(slide, x, y, w, h, items, size=20, color=INK, space=8):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.set('marL', str(Inches(0.32)))
        pPr.set('indent', str(-Inches(0.26)))
        bu = pPr.makeelement(qn('a:buChar'), {'char': '•'})
        pPr.append(bu)
        p.space_after = Pt(space)
        r = p.add_run()
        r.text = it
        r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(size), color
    return box


def rect(slide, x, y, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb = line
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def card(slide, x, y, w, h, title, text, fill=CARD, accent=BLUE, tsize=18, size=15):
    rect(slide, x, y, w, h, fill)
    rect(slide, x, y, 0.08, h, accent)
    tb(slide, x + 0.2, y + 0.1, w - 0.3, 0.5, title, tsize, True, DARK)
    tb(slide, x + 0.2, y + 0.58, w - 0.3, h - 0.65, text, size, False, INK)


def table(slide, x, y, w, rows, widths, size=13, head=True):
    t = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.36 * len(rows))).table
    for j, cw in enumerate(widths):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.text = ''
            p = c.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = str(val)
            hd = head and i == 0
            r.font.name, r.font.size, r.font.bold = FONT, Pt(size), hd or (j == 0)
            r.font.color.rgb = RGBColor(255, 255, 255) if hd else (GREY if row[-1] in ('No', 'No: strict order') else INK)
            c.fill.solid()
            c.fill.fore_color.rgb = BLUE if hd else (CARD if i % 2 else RGBColor(255, 255, 255))
            c.margin_top = c.margin_bottom = Inches(0.03)
    return t


def set_notes(slide, text):
    tf = slide.notes_slide.notes_text_frame
    if tf is not None:
        tf.text = text


def new(title, sub=None, notes=None):
    s = prs.slides.add_slide(LAYOUT)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    tb(s, 0.5, 0.45, 12.33, 0.75, title, 30, True, BLUE)
    if sub:
        tb(s, 0.5, 1.15, 12.33, 0.45, sub, 18, False, GREY)
    ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.5), Inches(1.68), Inches(12.83), Inches(1.68))
    ln.line.color.rgb = RGBColor(0xD0, 0xD7, 0xDE)
    tb(s, 0.5, 7.1, 11.5, 0.3, FOOT, 11, False, GREY)
    tb(s, 12.5, 7.1, 0.7, 0.3, str(len(prs.slides)), 11, False, GREY, PP_ALIGN.RIGHT)
    if notes:
        set_notes(s, notes)
    return s


def divider(kicker, title, sub=''):
    s = prs.slides.add_slide(LAYOUT)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    tb(s, 0.5, 2.7, 12.33, 0.6, kicker, 22, True, GREY, PP_ALIGN.CENTER)
    ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(5), Inches(3.45), Inches(8.33), Inches(3.45))
    ln.line.color.rgb = BLUE
    tb(s, 0.5, 3.65, 12.33, 1.4, title, 40, True, BLUE, PP_ALIGN.CENTER)
    if sub:
        tb(s, 1.0, 5.0, 11.33, 0.8, sub, 18, False, GREY, PP_ALIGN.CENTER)
    tb(s, 0.5, 7.1, 11.5, 0.3, FOOT, 11, False, GREY)
    tb(s, 12.5, 7.1, 0.7, 0.3, str(len(prs.slides)), 11, False, GREY, PP_ALIGN.RIGHT)
    return s


def src(s, text, y=6.6):
    tb(s, 0.5, y, 12.33, 0.4, text, 12, False, GREY)


def still(sid, v):
    out = os.path.join(STILL, f'{sid}_{v}_en.png')
    if not os.path.exists(out):
        prof = tempfile.mkdtemp()
        subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={prof}', '--window-size=1280,720',
                        '--virtual-time-budget=6000', f'--screenshot={out}', f'{DEMO}?video=1&s={sid}&v={v}&lang=en&final=1'],
                       check=True, capture_output=True)
    return out


# ------------------------------------------------------------------ slides
# content slides are the pictogram slides of the web deck (06_Slides/png, rendered by render_slides.py);
# scenario slides embed the videos
PNG = os.path.abspath(os.path.join(ROOT, '06_Slides', 'png'))


def image_slide(n):
    s = prs.slides.add_slide(LAYOUT)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    s.shapes.add_picture(os.path.join(PNG, f'en_{n:02d}.png'), 0, 0, prs.slide_width, prs.slide_height)
    return s


SCN = [('basic', 'Basic canvassing', 'A, PSU 1', ['Segment 1 first', 'Target reached: finish the segment', 'Two revisits at most'], ['Starts near the road', 'Leaves Segment 1 half done', 'Replaces a refusal']),
       ('quota1', 'Target reached in Segment 1', 'A, PSU 1', ['Finish all of Segment 1', 'No Segment 2', 'Extra interviews are kept'], ['Leaves at the 6th interview', 'Houses never visited', 'Alert A11']),
       ('flood', 'Flooded segment', 'D1, PSU 2', ['Stop and call', 'Supervisor approves: D1', 'Photo, source, approval'], ['Moves on without calling', 'No record, no code']),
       ('empty', 'Uninhabited segment', 'C1', ['Walk all of it', '"Empty area" record + photo', 'Code C1'], ['Codes C from the track', '3 hidden houses missed']),
       ('river', 'Segment across the river', 'E3, PSU 2', ['Never cross unsafely', 'Call: code E3', 'Try again with a canoe'], ['Interviews the wrong segment', 'Alert A2']),
       ('danger', 'Insecurity', 'J + F1', ['Safety first: leave', 'Call the team chief', 'Code J + F1'], ['Carries on in the fight', 'Incident not reported']),
       ('swamp', 'Swamp in part of a segment', 'J + D2', ['Do the accessible part', 'Code J + D2', 'Supervisor approves'], ['Codes A anyway', 'Houses vanish from the data']),
       ('two', 'Two enumerators', 'blocks', ['Blocks written before leaving', 'A = Segment 1, B = Segment 2', 'Each finishes their segment'], ['No blocks, same segments', 'Jump to a far segment', 'As in the July 2026 review']),
       ('below', 'Target not reached', 'PSU 6', ['Every segment done', 'PSU code 6', 'Never outside the PSU'], ['Goes to the next village', 'Alert A1: rejected']),
       ('emptypsu', 'Entirely empty PSU', 'C1, PSU 5', ['Check on the ground', 'Coordination approves backup', 'Start backup at Segment 1'], ['Picks a village itself', 'Data cannot be used']),
       ('g1', 'Satellite image', 'G1, PSU 2', ['Decided before fieldwork', 'Team does not go'], ['Codes G to avoid a walk', 'A segment with 10 houses lost'])]

for n in range(2, 48):
    if 21 <= n <= 42:
        i, v = (n - 21) // 2, ('correct', 'wrong')[(n - 21) % 2]
        sid, t, c, ok, bad = SCN[i]
        lst = ok if v == 'correct' else bad
        label = 'RIGHT PRACTICE' if v == 'correct' else 'WHAT NOT TO DO'
        s = new(f'{i + 1}. {t}', f'{label}  |  {c}')
        poster = still(sid, v)
        mp4 = os.path.join(VID, f'{sid}_{v}_en.mp4')
        if os.path.exists(mp4):
            s.shapes.add_movie(mp4, Inches(0.5), Inches(1.85), Inches(9.0), Inches(5.06), poster_frame_image=poster, mime_type='video/mp4')
        else:
            s.shapes.add_picture(poster, Inches(0.5), Inches(1.85), Inches(9.0), Inches(5.06))
        rect(s, 9.75, 1.85, 3.1, 5.06, OKBG if v == 'correct' else BADBG)
        rect(s, 9.75, 1.85, 0.08, 5.06, GREEN if v == 'correct' else RED)
        tb(s, 9.95, 1.95, 2.85, 0.5, label, 14, True, GREEN if v == 'correct' else RED)
        bullets(s, 9.9, 2.5, 2.9, 4.3, lst, 15, INK, 12)
    else:
        image_slide(n)

prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides')
