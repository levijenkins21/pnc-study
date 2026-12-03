#!/usr/bin/env python3
"""
Build Life & Health study chapters from LIFE-STUDY-TEXT.md
Following the pattern established in ch09_data.py
"""
import re
import json

# Read the full study text
with open('/home/ubuntu/.cursor/projects/agent-repos-pnc-study/uploads/LIFE-STUDY-TEXT_a2f6.md', 'r') as f:
    full_text = f.read()

# Chapter boundaries from grep output
CHAPTERS = {
    1: (5, 471, "Completing the Application, Underwriting, and Delivering the Policy"),
    2: (471, 1235, "Types of Life Policies"),
    3: (1235, 2001, "Life Policy Provisions, Riders, and Options"),
    4: (2001, 2763, "Retirement and Other Insurance Concepts"),
    5: (2763, 2883, "Field Underwriting Procedures"),
    6: (2883, 3485, "Types of Accident and Health Policies"),
    7: (3485, 3759, "Accident and Health Policy Provisions"),
    8: (3759, 4765, "Social Insurance and Other Health Insurance Concepts"),
    9: (4765, 5385, "Kansas Statutes and Regulations Common to All Lines"),
    10: (5385, 5757, "Kansas Statutes Pertinent to Life Insurance"),
    11: (5757, 7861, "Kansas Statutes Pertinent to Accident and Health Insurance"),
}

def extract_chapter(ch_num):
    """Extract chapter text by line numbers"""
    start, end, title = CHAPTERS[ch_num]
    lines = full_text.split('\n')
    chapter_lines = lines[start-1:end-1]
    return '\n'.join(chapter_lines), title

# Helper functions from ch09_data.py pattern
def kt(t): 
    return f'<div class="know-this"><div class="know-this-label">Know This</div><p>{t}</p></div>'

def nums(rows): 
    return '<div class="info-grid">' + ''.join(f'<div class="num-card"><div class="num-big">{a}</div><div class="num-desc">{b}</div></div>' for a,b in rows) + '</div>'

def info(rows): 
    return '<div class="info-grid">' + ''.join(f'<div class="info-row"><div class="info-label">{a}</div><div class="info-val">{b}</div></div>' for a,b in rows) + '</div>'

def ul(items): 
    return '<ul class="bullet">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'

# Save chapter data to JSON for processing
chapters_data = {}
for ch_num in CHAPTERS:
    if ch_num == 9:  # Skip Chapter 9 - already exists
        continue
    text, title = extract_chapter(ch_num)
    chapters_data[ch_num] = {
        'title': title,
        'text': text
    }

with open('/tmp/lh_chapters_raw.json', 'w') as f:
    json.dump(chapters_data, f, indent=2)

print(f"Extracted {len(chapters_data)} chapters to /tmp/lh_chapters_raw.json")
print("Chapter sizes (characters):")
for ch_num, data in sorted(chapters_data.items()):
    print(f"  Ch {ch_num:2d}: {len(data['text']):6d} - {data['title']}")
