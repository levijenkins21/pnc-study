#!/usr/bin/env python3
"""
Build individual quiz HTML files and question-banks.js
Much better quality questions extracted from study text
"""
import re
import json

# Load study text
with open('/home/ubuntu/.cursor/projects/agent-repos-pnc-study/uploads/LIFE-STUDY-TEXT_a2f6.md', 'r') as f:
    full_text = f.read()

lines = full_text.split('\n')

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
    start, end, title = CHAPTERS[ch_num]
    return '\n'.join(lines[start-1:end-1]), title

def clean(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", "&#39;")

def extract_better_questions(ch_num, text, title):
    """Extract high-quality exam-style questions from text"""
    questions = []
    
    # Extract numbered facts that make good questions
    # Look for specific patterns like time periods, dollar amounts, requirements
    
    # Pattern 1: Time periods and numbers
    time_facts = re.findall(r'(?:must|within|at least|every|after)\s+(\d+)\s+(day|days|week|weeks|month|months|year|years|hour|hours)([^.]*?)\.', text, re.IGNORECASE)
    for num, unit, context in time_facts[:5]:
        context_clean = context.strip()[:80]
        if len(context_clean) > 10:
            q = {
                'category': title[:30],
                'question': f'How long? {context_clean}',
                'choices': [
                    f'{num} {unit}',
                    f'{int(num)*2} {unit}',
                    f'{max(1, int(num)//2)} {unit}',
                    f'{int(num)+10} {unit}'
                ],
                'correct': 0,
                'explanation': f'{num} {unit}. {context_clean}'
            }
            questions.append(q)
    
    # Pattern 2: Dollar amounts
    dollar_facts = re.findall(r'\$(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:thousand|million|k|m)?([^.]*?)\.', text, re.IGNORECASE)
    for amount, context in dollar_facts[:3]:
        context_clean = context.strip()[:80]
        if len(context_clean) > 10 and len(amount) < 10:
            try:
                amt = int(amount.replace(',', ''))
                choices = [
                    f'${amount}',
                    f'${amt*2:,}',
                    f'${amt//2:,}',
                    f'${amt+1000:,}'
                ]
                q = {
                    'category': title[:30],
                    'question': f'What amount? {context_clean}',
                    'choices': choices,
                    'correct': 0,
                    'explanation': f'${amount}. {context_clean}'
                }
                questions.append(q)
            except:
                pass
    
    # Pattern 3: "KNOW THIS" blocks - convert to questions
    know_this = re.findall(r'KNOW THIS\s*\n+([^\n]+(?:\n(?![A-Z#])[^\n]+)*)', text, re.MULTILINE)
    for kt in know_this[:5]:
        kt_clean = kt.strip()[:200]
        if len(kt_clean) > 20:
            # True/False
            q = {
                'category': title[:30],
                'question': f'True or False: {kt_clean[:100]}',
                'choices': ['True', 'False', 'Only for life insurance', 'Only for health insurance'],
                'correct': 0,
                'explanation': kt_clean
            }
            questions.append(q)
    
    # Pattern 4: Definitions (term - definition format)
    terms = re.findall(r'^([A-Z][A-Za-z\s&-]+?)\s*-\s*(.+)$', text, re.MULTILINE)
    for term, defn in terms[:8]:
        term = term.strip()
        defn = defn.strip()
        if len(term) < 50 and len(defn) > 20 and len(defn) < 200:
            # What is X?
            wrong1 = "A type of insurance exclusion"
            wrong2 = "A policy rider"
            wrong3 = "A required disclosure"
            q = {
                'category': title[:30],
                'question': f'What is {term}?',
                'choices': [defn[:100], wrong1, wrong2, wrong3],
                'correct': 0,
                'explanation': defn[:150]
            }
            questions.append(q)
    
    # Pattern 5: "must" requirements
    musts = re.findall(r'(?:applicant|agent|insurer|producer|policy)\s+must\s+([^.]+)\.', text, re.IGNORECASE)
    for must in musts[:5]:
        must_clean = must.strip()[:100]
        if len(must_clean) > 15:
            q = {
                'category': title[:30],
                'question': f'Which is required? {must_clean[:60]}',
                'choices': [
                    must_clean[:80],
                    'Written permission from the state',
                    'A separate rider',
                    'Only for high-risk applicants'
                ],
                'correct': 0,
                'explanation': f'Must: {must_clean}'
            }
            questions.append(q)
    
    return questions[:15]  # Max 15 per chapter

# Build question bank for all chapters
all_questions = []
for ch_num in sorted(CHAPTERS.keys()):
    text, title = extract_chapter(ch_num)
    questions = extract_better_questions(ch_num, text, title)
    for q in questions:
        all_questions.append({
            'ch': ch_num,
            'cat': q['category'],
            'q': q['question'],
            'c': q['choices'],
            'a': q['correct'],
            'x': q['explanation']
        })
    print(f"Ch {ch_num:2d}: {len(questions):2d} questions - {title[:50]}")

print(f"\nTotal: {len(all_questions)} questions")

# Save to question-banks.js format
js_content = f'''// Life & Health Question Bank
// Auto-generated from study text

const LH_QUESTIONS = {json.dumps(all_questions, indent=2)};

// Export for use in quiz and exam pages
if (typeof module !== 'undefined' && module.exports) {{
  module.exports = {{ LH_QUESTIONS }};
}}
'''

with open('question-banks.js', 'w') as f:
    f.write(js_content)

print(f"\nSaved {len(all_questions)} questions to question-banks.js")
