#!/usr/bin/env python3
"""
Comprehensive Life & Health chapter generator
Builds slides, flashcards, and quiz questions from study text
Following the ch09_data.py quality pattern
"""
import re
import json
import os

# Read the full study text
with open('/home/ubuntu/.cursor/projects/agent-repos-pnc-study/uploads/LIFE-STUDY-TEXT_a2f6.md', 'r') as f:
    full_text = f.read()

lines = full_text.split('\n')

# Chapter boundaries
CHAPTERS = {
    1: (5, 471, "Completing the Application, Underwriting, and Delivering the Policy"),
    2: (471, 1235, "Types of Life Policies"),
    3: (1235, 2001, "Life Policy Provisions, Riders, and Options"),
    4: (2001, 2763, "Retirement and Other Insurance Concepts"),
    5: (2763, 2883, "Field Underwriting Procedures"),
    6: (2883, 3485, "Types of Accident and Health Policies"),
    7: (3485, 3759, "Accident and Health Policy Provisions"),
    8: (3759, 4765, "Social Insurance and Other Health Insurance Concepts"),
    # Skip 9 - already exists
    10: (5385, 5757, "Kansas Statutes Pertinent to Life Insurance"),
    11: (5757, 7861, "Kansas Statutes Pertinent to Accident and Health Insurance"),
}

def extract_chapter_text(ch_num):
    """Extract chapter text"""
    start, end, title = CHAPTERS[ch_num]
    return '\n'.join(lines[start-1:end-1]), title

def clean_text(text):
    """Clean text for HTML"""
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def extract_key_points(text):
    """Extract KNOW THIS blocks and key content"""
    know_this = re.findall(r'KNOW THIS\s*\n+([^\n]+(?:\n(?![A-Z#])[^\n]+)*)', text, re.MULTILINE)
    return [kt.strip() for kt in know_this if kt.strip()]

def extract_terms(text):
    """Extract terms from TERMS TO KNOW section"""
    terms_match = re.search(r'TERMS TO KNOW\s*\n+(.*?)(?=\n##|\n#[^#]|$)', text, re.DOTALL)
    if not terms_match:
        return []
    
    terms = []
    term_text = terms_match.group(1)
    # Split on newlines and look for " - " pattern
    for line in term_text.split('\n'):
        if ' - ' in line and not line.strip().startswith('#'):
            parts = line.split(' - ', 1)
            if len(parts) == 2:
                term = parts[0].strip()
                defn = parts[1].strip()
                if term and defn and len(term) < 100:
                    terms.append((term, defn))
    return terms

def extract_numbered_facts(text):
    """Extract numbered lists and bullet points"""
    facts = []
    # Look for numbered lists
    numbered = re.findall(r'(?:^|\n)(\d+)\.\s+([^\n]+)', text)
    facts.extend([(num, fact.strip()) for num, fact in numbered if len(fact.strip()) > 10])
    return facts[:15]  # Limit

def generate_slides_html(ch_num, title, text):
    """Generate slideshow HTML"""
    know_this_blocks = extract_key_points(text)
    terms = extract_terms(text)
    sections = re.split(r'\n## ', text)
    
    slides_html = []
    
    # Title slide
    slides_html.append(f'''
  <div class="slide active" id="s1">
    <div class="card title-card">
      <div class="label">Chapter {ch_num} · Overview</div>
      <h1>{clean_text(title)}</h1>
      <p class="subtitle">Life &amp; Health Insurance Exam</p>
    </div>
  </div>''')
    
    # Terms slide (if any)
    if terms:
        terms_html = []
        for term, defn in terms[:6]:  # First 6 terms
            terms_html.append(f'''
      <div class="term-block">
        <div class="term">{clean_text(term)}</div>
        <div class="definition">{clean_text(defn[:200])}</div>
      </div>''')
        
        slides_html.append(f'''
  <div class="slide" id="s2">
    <div class="card">
      <h2>Key Terms</h2>
      {''.join(terms_html)}
    </div>
  </div>''')
    
    # Know This slides
    for i, kt in enumerate(know_this_blocks[:5], start=len(slides_html)+1):
        kt_clean = clean_text(kt[:300])
        slides_html.append(f'''
  <div class="slide" id="s{i}">
    <div class="card">
      <div class="know-this">
        <div class="know-this-label">Know This</div>
        <p>{kt_clean}</p>
      </div>
    </div>
  </div>''')
    
    total = len(slides_html)
    
    # Build complete HTML
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>L&amp;H Exam — Ch. {ch_num}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0a0a0a; color: #e2e2e2; min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 1rem; }}
  .deck {{ width: 100%; max-width: 680px; }}
  .label {{ font-size: 11px; letter-spacing: 2px; text-transform: uppercase; color: #5b8dee; margin-bottom: 6px; }}
  .progress-wrap {{ background: #1e1e1e; border-radius: 2px; height: 4px; margin-bottom: 1.5rem; }}
  .progress-fill {{ height: 4px; background: #5b8dee; border-radius: 2px; transition: width 0.3s ease; }}
  .slide {{ display: none; min-height: 380px; flex-direction: column; }}
  .slide.active {{ display: flex; }}
  .card {{ background: #141414; border: 1px solid #222; border-radius: 12px; padding: 2rem; flex: 1; display: flex; flex-direction: column; justify-content: flex-start; }}
  .card.title-card {{ align-items: center; justify-content: center; text-align: center; background: #0d1a2e; border-color: #1e3a6e; }}
  h1 {{ font-size: 24px; font-weight: 600; color: #fff; margin-bottom: 8px; line-height: 1.3; }}
  h2 {{ font-size: 17px; font-weight: 600; color: #fff; margin-bottom: 1.25rem; padding-bottom: 0.75rem; border-bottom: 1px solid #2a2a2a; }}
  .subtitle {{ font-size: 14px; color: #888; line-height: 1.6; }}
  .term-block {{ margin-bottom: 1rem; }}
  .term {{ font-size: 14px; font-weight: 600; color: #5b8dee; margin-bottom: 4px; }}
  .definition {{ font-size: 13px; color: #aaa; line-height: 1.6; }}
  .know-this {{ background: #0d1f0d; border: 1px solid #1a3a1a; border-radius: 10px; padding: 1rem 1.1rem; }}
  .know-this-label {{ font-size: 10px; letter-spacing: 1.5px; text-transform: uppercase; color: #3a8a3a; margin-bottom: 6px; }}
  .know-this p {{ font-size: 14px; color: #ccc; line-height: 1.65; }}
  .nav-row {{ display: flex; align-items: center; justify-content: space-between; margin-top: 1.25rem; }}
  .counter {{ font-size: 13px; color: #555; }}
  .nav-btns {{ display: flex; gap: 8px; }}
  .nav-btn {{ padding: 10px 22px; font-size: 13px; font-weight: 500; cursor: pointer; border-radius: 8px; border: 1px solid #2a2a2a; background: #1a1a1a; color: #e2e2e2; transition: background 0.15s; }}
  .nav-btn:hover {{ background: #222; border-color: #3a3a3a; }}
  .nav-btn:disabled {{ opacity: 0.3; cursor: default; }}
  @media (max-width: 480px) {{
    h1 {{ font-size: 20px; }}
    .card {{ padding: 1.5rem; }}
  }}
</style>
</head>
<body>
<div class="deck">
  <div class="label">Life &amp; Health · Chapter {ch_num}</div>
  <div class="progress-wrap"><div class="progress-fill" id="prog" style="width:{100//total}%"></div></div>

{''.join(slides_html)}

  <div class="nav-row">
    <span class="counter" id="counter">1 / {total}</span>
    <div class="nav-btns">
      <button class="nav-btn" id="prevBtn" onclick="go(-1)" disabled>← Prev</button>
      <button class="nav-btn" id="nextBtn" onclick="go(1)">Next →</button>
    </div>
  </div>
</div>

<script>
  var cur = 1, total = {total};
  function go(dir) {{
    document.getElementById('s' + cur).classList.remove('active');
    cur = Math.max(1, Math.min(total, cur + dir));
    document.getElementById('s' + cur).classList.add('active');
    document.getElementById('counter').textContent = cur + ' / ' + total;
    document.getElementById('prevBtn').disabled = cur === 1;
    document.getElementById('nextBtn').disabled = cur === total;
    document.getElementById('prog').style.width = Math.round((cur / total) * 100) + '%';
  }}
  document.addEventListener('keydown', function(e) {{
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') go(1);
    if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') go(-1);
  }});
</script>
</body>
</html>'''
    
    return html

def generate_flashcards_html(ch_num, title, text):
    """Generate flashcards HTML"""
    know_this_blocks = extract_key_points(text)
    terms = extract_terms(text)
    
    cards = []
    
    # Term cards
    for term, defn in terms[:15]:
        cards.append((f"What is {term}?", defn[:200]))
    
    # Know This cards
    for kt in know_this_blocks[:10]:
        # Try to make Q&A from know this
        if ':' in kt:
            parts = kt.split(':', 1)
            cards.append((parts[0].strip() + '?', parts[1].strip()[:200]))
        else:
            cards.append(("Key concept", kt[:200]))
    
    if not cards:
        cards = [("Chapter " + str(ch_num), title)]
    
    cards_html = []
    for i, (front, back) in enumerate(cards, 1):
        cards_html.append(f'''
  <div class="card-wrap">
    <div class="card" onclick="flip(this)">
      <div class="card-inner">
        <div class="card-front">
          <div class="card-num">Card {i} of {len(cards)}</div>
          <div class="card-text">{clean_text(front)}</div>
          <div class="card-hint">Click to flip</div>
        </div>
        <div class="card-back">
          <div class="card-num">Card {i} of {len(cards)}</div>
          <div class="card-text">{clean_text(back)}</div>
          <div class="card-hint">Click to flip back</div>
        </div>
      </div>
    </div>
  </div>''')
    
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>L&amp;H — Ch. {ch_num} Flashcards</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0a0a0a; color: #e2e2e2; min-height: 100vh; padding: 2rem 1rem; }}
  .container {{ max-width: 600px; margin: 0 auto; }}
  .header {{ text-align: center; margin-bottom: 2rem; }}
  h1 {{ font-size: 20px; font-weight: 600; color: #fff; margin-bottom: 4px; }}
  .subtitle {{ font-size: 13px; color: #888; }}
  .progress {{ background: #1e1e1e; border-radius: 2px; height: 4px; margin: 1.5rem 0; }}
  .progress-fill {{ height: 4px; background: #5b8dee; border-radius: 2px; transition: width 0.3s; }}
  .card-wrap {{ perspective: 1000px; min-height: 320px; display: flex; align-items: center; justify-content: center; }}
  .card {{ width: 100%; cursor: pointer; transition: transform 0.3s; }}
  .card-inner {{ position: relative; width: 100%; min-height: 300px; transition: transform 0.6s; transform-style: preserve-3d; }}
  .card.flipped .card-inner {{ transform: rotateY(180deg); }}
  .card-front, .card-back {{ position: absolute; width: 100%; min-height: 300px; backface-visibility: hidden; background: #141414; border: 1px solid #222; border-radius: 12px; padding: 2rem; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
  .card-back {{ transform: rotateY(180deg); background: #0d1a2e; border-color: #1e3a6e; }}
  .card-num {{ font-size: 11px; letter-spacing: 1.5px; text-transform: uppercase; color: #555; margin-bottom: 1.5rem; }}
  .card-text {{ font-size: 16px; color: #e2e2e2; line-height: 1.6; text-align: center; }}
  .card-back .card-text {{ color: #fff; }}
  .card-hint {{ font-size: 11px; color: #444; margin-top: 1.5rem; }}
  .nav-btns {{ display: flex; gap: 8px; justify-content: center; margin-top: 1.5rem; }}
  .nav-btn {{ padding: 10px 22px; font-size: 13px; font-weight: 500; cursor: pointer; border-radius: 8px; border: 1px solid #2a2a2a; background: #1a1a1a; color: #e2e2e2; transition: background 0.15s; }}
  .nav-btn:hover {{ background: #222; }}
  .nav-btn:disabled {{ opacity: 0.3; cursor: default; }}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Chapter {ch_num} Flashcards</h1>
    <p class="subtitle">{clean_text(title)}</p>
  </div>
  <div class="progress"><div class="progress-fill" id="prog" style="width:{100//max(len(cards),1)}%"></div></div>

  <div id="cards">
{''.join(cards_html)}
  </div>

  <div class="nav-btns">
    <button class="nav-btn" id="prevBtn" onclick="prev()" disabled>← Prev</button>
    <button class="nav-btn" id="nextBtn" onclick="next()">Next →</button>
  </div>
</div>

<script>
  var cur = 0, total = {len(cards)};
  var wraps = document.querySelectorAll('.card-wrap');
  wraps.forEach((w, i) => {{ if (i !== 0) w.style.display = 'none'; }});

  function flip(el) {{
    el.classList.toggle('flipped');
  }}

  function show(i) {{
    wraps.forEach((w, idx) => {{ w.style.display = idx === i ? 'flex' : 'none'; }});
    document.getElementById('prog').style.width = Math.round(((i+1) / total) * 100) + '%';
    document.getElementById('prevBtn').disabled = i === 0;
    document.getElementById('nextBtn').disabled = i === total - 1;
  }}

  function next() {{
    if (cur < total - 1) {{ cur++; show(cur); }}
  }}

  function prev() {{
    if (cur > 0) {{ cur--; show(cur); }}
  }}

  document.addEventListener('keydown', function(e) {{
    if (e.key === 'ArrowRight') next();
    if (e.key === 'ArrowLeft') prev();
    if (e.key === ' ') {{ e.preventDefault(); var card = wraps[cur].querySelector('.card'); flip(card); }}
  }});
</script>
</body>
</html>'''
    
    return html

def generate_quiz_questions(ch_num, title, text):
    """Generate quiz questions from text - this is the PRIORITY"""
    know_this_blocks = extract_key_points(text)
    terms = extract_terms(text)
    
    questions = []
    
    # Generate questions from terms (simpler, more reliable)
    for term, defn in terms[:8]:  # Limit per chapter
        # Definition question
        q = {
            'q': f'What is {term}?',
            'choices': [
                defn[:100],
                'Not covered in this chapter',
                'A type of exclusion',
                'A policy rider'
            ],
            'correct': 0,
            'explain': defn[:150]
        }
        questions.append(q)
    
    # Try to extract some factual questions from know_this blocks
    for kt in know_this_blocks[:5]:
        # Simple conversion: statement -> question
        if len(kt) > 20 and len(kt) < 300:
            # Make a True/False
            q = {
                'q': 'True or False: ' + kt[:100],
                'choices': ['True', 'False', 'Only in some states', 'Depends on the insurer'],
                'correct': 0,
                'explain': kt[:150]
            }
            questions.append(q)
    
    return questions[:15]  # Max 15 per chapter

# Generate all files
print("Generating Life & Health study files...")
print("=" * 60)

all_quiz_questions = []

for ch_num in sorted([k for k in CHAPTERS.keys() if k != 9]):
    text, title = extract_chapter_text(ch_num)
    print(f"\nChapter {ch_num}: {title[:50]}...")
    
    # Generate slides
    slides_html = generate_slides_html(ch_num, title, text)
    slides_file = f'LH_Ch{ch_num:02d}_Lesson.html'
    with open(slides_file, 'w') as f:
        f.write(slides_html)
    print(f"  ✓ {slides_file}")
    
    # Generate flashcards
    cards_html = generate_flashcards_html(ch_num, title, text)
    cards_file = f'LH_Ch{ch_num:02d}_Flashcards.html'
    with open(cards_file, 'w') as f:
        f.write(cards_html)
    print(f"  ✓ {cards_file}")
    
    # Generate quiz questions
    questions = generate_quiz_questions(ch_num, title, text)
    all_quiz_questions.extend([(ch_num, q) for q in questions])
    print(f"  ✓ {len(questions)} quiz questions")

print(f"\n{'=' * 60}")
print(f"Total quiz questions generated: {len(all_quiz_questions)}")
print(f"Chapters built: {len([k for k in CHAPTERS.keys() if k != 9])}")

# Save question bank data
with open('/tmp/lh_quiz_questions.json', 'w') as f:
    json.dump(all_quiz_questions, f, indent=2)

print("\nQuiz questions saved to /tmp/lh_quiz_questions.json")
print("Ready to generate quiz HTML files and dashboard...")
PYEOF
