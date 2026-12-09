import json
import os
from typing import Dict, Any, List, Optional
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from backend.engine.llm_provider import generate_llm_content
from backend.engine.candidate_gen import generate_candidates
from backend.engine.retrieval import gather_evidence_for_candidate
from backend.engine.scoring import score_candidate
from backend.engine.filtering import filter_candidates
from backend.engine.gap_usp import generate_gap_and_usp

COLOR_THEMES = {
    "pink": {
        "name": "Pastel Pink",
        "bg": RGBColor(253, 242, 244),       # Soft blush #fdf2f4
        "card_bg": RGBColor(255, 255, 255),  # Crisp white
        "card_border": RGBColor(244, 207, 216), # Soft rose border
        "title": RGBColor(112, 38, 70),      # Deep plum
        "accent": RGBColor(184, 51, 106),    # Dark rose accent
        "text_primary": RGBColor(45, 20, 32), # Deep plum charcoal
        "text_secondary": RGBColor(115, 80, 98), # Muted plum gray
        "badge_bg": RGBColor(184, 51, 106),
        "badge_text": RGBColor(255, 255, 255)
    },
    "green": {
        "name": "Pastel Green",
        "bg": RGBColor(244, 249, 246),       # Pale sage #f4f9f6
        "card_bg": RGBColor(255, 255, 255),  # Crisp white
        "card_border": RGBColor(204, 227, 214), # Soft mint border
        "title": RGBColor(27, 67, 50),       # Deep forest green
        "accent": RGBColor(45, 106, 79),     # Muted forest green
        "text_primary": RGBColor(24, 38, 30), # Dark forest charcoal
        "text_secondary": RGBColor(82, 110, 94), # Muted sage gray
        "badge_bg": RGBColor(45, 106, 79),
        "badge_text": RGBColor(255, 255, 255)
    },
    "purple": {
        "name": "Pastel Purple",
        "bg": RGBColor(248, 245, 252),       # Soft lavender #f8f5fc
        "card_bg": RGBColor(255, 255, 255),  # Crisp white
        "card_border": RGBColor(220, 210, 236), # Soft lilac border
        "title": RGBColor(68, 38, 110),      # Deep purple
        "accent": RGBColor(114, 66, 178),    # Muted violet accent
        "text_primary": RGBColor(32, 20, 48), # Dark violet charcoal
        "text_secondary": RGBColor(104, 88, 126), # Muted purple gray
        "badge_bg": RGBColor(114, 66, 178),
        "badge_text": RGBColor(255, 255, 255)
    },
    "blue": {
        "name": "Pastel Blue",
        "bg": RGBColor(242, 247, 252),       # Soft powder blue #f2f7fc
        "card_bg": RGBColor(255, 255, 255),  # Crisp white
        "card_border": RGBColor(202, 220, 239), # Soft sky border
        "title": RGBColor(20, 48, 85),       # Deep navy
        "accent": RGBColor(44, 105, 175),    # Muted slate blue accent
        "text_primary": RGBColor(15, 30, 52), # Dark navy charcoal
        "text_secondary": RGBColor(85, 108, 138), # Muted navy gray
        "badge_bg": RGBColor(44, 105, 175),
        "badge_text": RGBColor(255, 255, 255)
    },
    "peach": {
        "name": "Pastel Peach",
        "bg": RGBColor(254, 246, 240),       # Soft apricot #fef6f0
        "card_bg": RGBColor(255, 255, 255),  # Crisp white
        "card_border": RGBColor(247, 218, 200), # Soft peach border
        "title": RGBColor(96, 42, 18),       # Deep brown terracotta
        "accent": RGBColor(185, 80, 35),     # Muted terracotta accent
        "text_primary": RGBColor(42, 24, 16), # Dark espresso charcoal
        "text_secondary": RGBColor(128, 88, 70), # Muted terracotta gray
        "badge_bg": RGBColor(185, 80, 35),
        "badge_text": RGBColor(255, 255, 255)
    },
    "orange": { # Alias for peach
        "name": "Pastel Peach",
        "bg": RGBColor(254, 246, 240),
        "card_bg": RGBColor(255, 255, 255),
        "card_border": RGBColor(247, 218, 200),
        "title": RGBColor(96, 42, 18),
        "accent": RGBColor(185, 80, 35),
        "text_primary": RGBColor(42, 24, 16),
        "text_secondary": RGBColor(128, 88, 70),
        "badge_bg": RGBColor(185, 80, 35),
        "badge_text": RGBColor(255, 255, 255)
    },
    "minimal": {
        "name": "Minimal Light",
        "bg": RGBColor(250, 250, 248),       # Off-white cream #fafaf8
        "card_bg": RGBColor(255, 255, 255),  # Pure white
        "card_border": RGBColor(226, 232, 240), # Soft slate ice border
        "title": RGBColor(15, 23, 42),       # Dark slate navy
        "accent": RGBColor(79, 70, 229),     # Subtle indigo accent
        "text_primary": RGBColor(15, 23, 42), # Dark slate
        "text_secondary": RGBColor(71, 85, 105), # Slate gray
        "badge_bg": RGBColor(15, 23, 42),
        "badge_text": RGBColor(255, 255, 255)
    },
    "dark": { # Default fallback map to Minimal Light for light aesthetic
        "name": "Minimal Light",
        "bg": RGBColor(250, 250, 248),
        "card_bg": RGBColor(255, 255, 255),
        "card_border": RGBColor(226, 232, 240),
        "title": RGBColor(15, 23, 42),
        "accent": RGBColor(79, 70, 229),
        "text_primary": RGBColor(15, 23, 42),
        "text_secondary": RGBColor(71, 85, 105),
        "badge_bg": RGBColor(15, 23, 42),
        "badge_text": RGBColor(255, 255, 255)
    },
    "custom": {
        "name": "Pastel Pink",
        "bg": RGBColor(253, 242, 244),
        "card_bg": RGBColor(255, 255, 255),
        "card_border": RGBColor(244, 207, 216),
        "title": RGBColor(112, 38, 70),
        "accent": RGBColor(184, 51, 106),
        "text_primary": RGBColor(45, 20, 32),
        "text_secondary": RGBColor(115, 80, 98),
        "badge_bg": RGBColor(184, 51, 106),
        "badge_text": RGBColor(255, 255, 255)
    }
}

def generate_dynamic_slides(
    concept: Dict[str, Any],
    gap_usp: Dict[str, Any],
    evidence: List[Dict[str, Any]],
    slide_count: int = 10,
    focus: str = "balanced",
    team_members: str = "Aarav, Riya, Karan, Meera",
    color_theme: str = "dark"
) -> List[Dict[str, Any]]:
    """
    Generates exact slide_count dynamic presentation slides backed by retrieved evidence context.
    Strict rules:
    - Slide 1 MUST be a dedicated title/cover slide with project title, tagline, and team member names.
    - Slide 2 MUST be the Problem statement.
    - Content slides MUST be structured with clear titles, 4-6 concise bullet points, and visual slide variety.
    - Last slide MUST be a dedicated THANK YOU slide.
    - NO fake/fabricated statistics or metrics.
    """
    evidence_citations = "\n".join([f"- [{e.get('source', 'web').upper()}] {e.get('title')}: {e.get('description')} ({e.get('url')})" for e in evidence])
    
    system_prompt = (
        f"You are NOVA's Pitch Slide Deck Generator creating a competition-ready presentation deck.\n"
        f"Generate EXACTLY {slide_count} presentation slides.\n"
        f"Presentation Focus: {focus}.\n"
        f"Team Members: {team_members}.\n\n"
        "SLIDE STRUCTURE MANDATES:\n"
        "1. Slide 1 MUST be a dedicated Cover Title Slide with keys: slide_type='title', title=(Project Name), subtitle=(Catchy 1-line tagline), bullets=[]. Do NOT place problem analysis or detailed notes on Slide 1.\n"
        "2. Slide 2 MUST be 'THE PROBLEM' analyzing what is happening, who experiences it, why existing approaches fail, consequences, and root cause.\n"
        "3. Intermediate content slides MUST cover: OUR SOLUTION, TECHNICAL ARCHITECTURE, CORE FEATURES, COMPETITIVE LANDSCAPE & GAP ANALYSIS, IMPLEMENTATION ROADMAP, and TARGET IMPACT.\n"
        "4. The LAST slide MUST be a dedicated THANK YOU slide with slide_type='thank_you', title='THANK YOU', subtitle='Questions & Pitch Discussion', bullets=[].\n"
        "5. CONTENT GUIDELINES: Content slides should have 4-6 concise bullet points. No huge paragraphs. No tiny text. NO fabricated statistics (do NOT invent market sizes, percentages, user numbers, or fake claims). Phrase goals as target/proposed milestones unless directly cited from evidence.\n\n"
        "Return ONLY a JSON array containing EXACTLY " + str(slide_count) + " slide objects with keys:\n"
        "- slide_number: integer (1 to " + str(slide_count) + ")\n"
        "- slide_type: string ('title', 'problem', 'solution', 'features', 'architecture', 'comparison', 'roadmap', 'impact', 'thank_you')\n"
        "- title: slide title string\n"
        "- subtitle: optional subtitle string for title/thank_you slides\n"
        "- bullets: list of string bullet points\n"
        "- evidence_citation: optional string citing source URL/title if stats are referenced"
    )
    
    user_prompt = (
        f"Target Slide Count: EXACTLY {slide_count}\n"
        f"Project Title: {concept.get('title')}\n"
        f"Tagline: {concept.get('one_line_description', 'AI Innovation')}\n"
        f"Problem: {concept.get('problem')}\n"
        f"Proposed Solution: {gap_usp.get('proposed_solution')}\n"
        f"Identified Gap: {gap_usp.get('identified_gap')}\n"
        f"Technical USP: {gap_usp.get('usp')}\n"
        f"Proposed Mechanism: {concept.get('proposed_mechanism')}\n"
        f"Team Members: {team_members}\n\n"
        f"Retrieved Evidence Context:\n{evidence_citations}\n\n"
        f"Generate exactly {slide_count} structured competition-ready slides."
    )
    
    raw = generate_llm_content(system_prompt, user_prompt, prompt_type="pitch_slides", json_mode=True)
    
    slides = []
    try:
        clean = raw.strip()
        if "```json" in clean:
            clean = clean.split("```json")[1].split("```")[0].strip()
        elif "```" in clean:
            clean = clean.split("```")[1].split("```")[0].strip()
            
        parsed = json.loads(clean)
        if isinstance(parsed, list):
            slides = parsed
    except Exception as e:
        print(f"[Pitch] Dynamic slide generation parse error: {e}")

    # Ensure valid slide types & EXACT slide count if LLM miscounted or output wrong format
    if len(slides) != slide_count or not slides or slides[0].get("slide_type") != "title":
        slides = build_fallback_exact_slides(concept, gap_usp, evidence, slide_count, team_members)
    else:
        # Guarantee Slide 1 is title and last slide is thank_you
        slides[0]["slide_type"] = "title"
        if not slides[0].get("subtitle"):
            slides[0]["subtitle"] = concept.get("one_line_description", "Competition Pitch Deck")
        
        if slide_count > 1:
            slides[-1]["slide_type"] = "thank_you"
            slides[-1]["title"] = "THANK YOU"
            slides[-1]["subtitle"] = "Questions & Pitch Discussion"
            slides[-1]["bullets"] = []

        for idx, s in enumerate(slides, 1):
            s["slide_number"] = idx

    return slides

def build_fallback_exact_slides(
    concept: Dict[str, Any],
    gap_usp: Dict[str, Any],
    evidence: List[Dict[str, Any]],
    slide_count: int,
    team_members: str = "Aarav, Riya, Karan, Meera"
) -> List[Dict[str, Any]]:
    """
    Fallback exact slide count builder creating competition-ready structure.
    """
    title = concept.get('title', 'NOVA Differentiated Project')
    desc = concept.get("one_line_description", "Competition Pitch Presentation")
    prob = concept.get("problem", "Current workflows suffer from structural inefficiencies.")
    sol = gap_usp.get("proposed_solution", "Modular AI engine providing verifiable automation.")
    gap = gap_usp.get("identified_gap", "Lack of real-time evidence verification in current tools.")
    usp = gap_usp.get("usp", "Unfair technical advantage via zero-latency indexing.")
    mech = concept.get("proposed_mechanism", "Event-driven micro-services architecture.")

    base_slides = [
        {
            "slide_number": 1,
            "slide_type": "title",
            "title": title,
            "subtitle": desc,
            "bullets": []
        },
        {
            "slide_number": 2,
            "slide_type": "problem",
            "title": "The Problem Landscape",
            "bullets": [
                f"Core Challenge: {prob}",
                "Target Audience Impact: Developers, teams, and domain operators face constant operational friction.",
                "Current Limitation: Existing approaches rely on static heuristics without real-time verification.",
                "Negative Consequences: High error vulnerability, inefficient resource utilization, and delayed delivery.",
                "Structural Root Cause: Fragmented toolchains and lack of automated gap discovery."
            ]
        },
        {
            "slide_number": 3,
            "slide_type": "solution",
            "title": "Our Proposed Solution",
            "bullets": [
                f"Core Innovation: {sol}",
                "User Value Proposition: Automated execution with end-to-end evidence grounding.",
                "Key Differentiator: Dynamic problem reinterpretation and automated gap discovery.",
                "Target Outcome: Significant reduction in deployment friction and manual oversight.",
                "Deployment Architecture: Scalable, modular cloud-native service model."
            ]
        },
        {
            "slide_number": 4,
            "slide_type": "features",
            "title": "Core Technical Pillars & Features",
            "bullets": [
                f"Pillar 1 - Unfair USP: {usp}",
                "Pillar 2 - Evidence Verification: Grounded benchmarking against existing open-source solutions.",
                "Pillar 3 - Adaptive Execution: Dynamic workflow routing and resilient error handling.",
                "Pillar 4 - Seamless Integration: Standardized API endpoints for rapid developer adoption."
            ]
        },
        {
            "slide_number": 5,
            "slide_type": "architecture",
            "title": "Technical Architecture & Workflow",
            "bullets": [
                f"Proposed Technical Mechanism: {mech}",
                "Data Layer: Real-time evidence indexing and repository analysis.",
                "Logic Engine: Multi-stage candidate filter, scoring engine, and gap analyzer.",
                "Presentation & Export: Dynamic widescreen presentation and artifact generator."
            ]
        },
        {
            "slide_number": 6,
            "slide_type": "comparison",
            "title": "Competitive Landscape & Market Gap",
            "bullets": [
                f"Identified Market Gap: {gap}",
                "Existing Solutions: High saturation of generic, ungrounded templates.",
                "NOVA Approach: Verifiable evidence citations and differentiated technical architecture.",
                "Defensibility: Proprietary scoring calibration and continuous evidence retrieval."
            ]
        },
        {
            "slide_number": 7,
            "slide_type": "roadmap",
            "title": "Implementation Plan & Roadmap",
            "bullets": [
                "Phase 1: Architecture specification & benchmark suite validation.",
                "Phase 2: Core MVP engine build & evidence integration.",
                "Phase 3: Security audit, stress testing, and initial user feedback.",
                "Phase 4: Production launch & ecosystem expansion."
            ]
        },
        {
            "slide_number": 8,
            "slide_type": "impact",
            "title": "Target Impact & Feasibility",
            "bullets": [
                f"Evidence Proof: Verified against {len(evidence)} retrieved benchmark sources.",
                "Target Reliability: High system availability with low runtime latency.",
                "MVP Hypothesis Goal: Deliver competition-ready pitch decks in seconds.",
                "Feasibility Rating: Strong technical viability backed by concrete execution milestones."
            ]
        }
    ]

    if slide_count == 1:
        result = base_slides[:1]
    elif slide_count == 2:
        result = [base_slides[0], {"slide_number": 2, "slide_type": "thank_you", "title": "THANK YOU", "subtitle": "Questions & Pitch Discussion", "bullets": []}]
    elif slide_count <= len(base_slides):
        result = list(base_slides[:slide_count - 1])
        result.append({
            "slide_number": slide_count,
            "slide_type": "thank_you",
            "title": "THANK YOU",
            "subtitle": "Questions & Pitch Discussion",
            "bullets": []
        })
    else:
        result = list(base_slides)
        extra_count = slide_count - len(base_slides)
        for i in range(1, extra_count):
            result.append({
                "slide_number": len(result) + 1,
                "slide_type": "general",
                "title": f"Deep Dive Phase {i}: Technical Execution",
                "bullets": [
                    f"Detailed execution milestone {i} for {title}.",
                    "System performance benchmarking and observability metrics.",
                    "User feedback integration and continuous optimization.",
                    "Risk mitigation strategy and deployment governance."
                ]
            })
        result.append({
            "slide_number": slide_count,
            "slide_type": "thank_you",
            "title": "THANK YOU",
            "subtitle": "Questions & Pitch Discussion",
            "bullets": []
        })

    for idx, s in enumerate(result, 1):
        s["slide_number"] = idx

    return result

def create_pptx_file(
    project_title: str,
    slides: List[Dict[str, Any]],
    output_filepath: str,
    team_members: str = "Aarav, Riya, Karan, Meera",
    color_theme: str = "dark",
    competition: str = "Global AI Innovation Challenge",
    domain: str = "Artificial Intelligence"
) -> str:
    """
    Renders structured competition-ready slides into a modern downloadable PPTX file.
    Uses selected visual theme, clear typography hierarchy, and visual slide layouts.
    """
    theme = COLOR_THEMES.get(color_theme.lower(), COLOR_THEMES["dark"])
    font_family = "Segoe UI" if os.name == "nt" else "Calibri"

    prs = Presentation()
    # Set 16:9 widescreen layout
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    blank_slide_layout = prs.slide_layouts[6]
    
    # Parse team members nicely
    team_clean = [m.strip() for m in team_members.replace("\n", "•").replace(",", "•").split("•") if m.strip()]
    formatted_team = " • ".join(team_clean) if team_clean else team_members

    for slide_index, slide_data in enumerate(slides):
        slide = prs.slides.add_slide(blank_slide_layout)
        stype = slide_data.get("slide_type", "general").lower()
        stitle = slide_data.get("title", "")
        sbullets = slide_data.get("bullets", [])
        ssubtitle = slide_data.get("subtitle", "")
        
        # 1. Dark / Theme background shape
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.33), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = theme["bg"]
        bg.line.fill.background()
        
        # 2. Top Accent strip
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.33), Inches(0.12))
        strip.fill.solid()
        strip.fill.fore_color.rgb = theme["accent"]
        strip.line.fill.background()

        # ==========================================
        # CASE 1: TITLE / COVER SLIDE (SLIDE 1)
        # ==========================================
        if stype == "title" or slide_index == 0:
            # Top Badge
            badge_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.73), Inches(0.4))
            btf = badge_box.text_frame
            btf.word_wrap = True
            bp = btf.paragraphs[0]
            bp.text = "PITCHATHON PRESENTATION   •   NOVA INTELLIGENCE ENGINE"
            bp.font.name = font_family
            bp.font.size = Pt(11)
            bp.font.bold = True
            bp.font.color.rgb = theme["title"]

            # Main Project Title
            title_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.1), Inches(11.73), Inches(1.8))
            ttf = title_box.text_frame
            ttf.word_wrap = True
            tp = ttf.paragraphs[0]
            tp.text = project_title or stitle or "NOVA Pitch Deck"
            tp.font.name = font_family
            tp.font.size = Pt(40)
            tp.font.bold = True
            tp.font.color.rgb = theme["text_primary"]

            # Tagline / Subtitle
            sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(3.0), Inches(11.73), Inches(1.2))
            stf = sub_box.text_frame
            stf.word_wrap = True
            sp = stf.paragraphs[0]
            sp.text = f'"{ssubtitle or "Turning overlooked campus problems into actionable solutions."}"'
            sp.font.name = font_family
            sp.font.size = Pt(20)
            sp.font.italic = True
            sp.font.color.rgb = theme["title"]

            # Team & Context Footer Card Shape
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(4.5), Inches(11.73), Inches(2.2))
            card.fill.solid()
            card.fill.fore_color.rgb = theme["card_bg"]
            card.line.color.rgb = theme["card_border"]
            card.line.width = Pt(1.5)

            ctf = card.text_frame
            ctf.word_wrap = True
            ctf.margin_left = Inches(0.4)
            ctf.margin_top = Inches(0.3)

            cp1 = ctf.paragraphs[0]
            cp1.text = "TEAM MEMBERS"
            cp1.font.name = font_family
            cp1.font.size = Pt(11)
            cp1.font.bold = True
            cp1.font.color.rgb = theme["accent"]
            cp1.space_after = Pt(4)

            cp2 = ctf.add_paragraph()
            cp2.text = formatted_team
            cp2.font.name = font_family
            cp2.font.size = Pt(18)
            cp2.font.bold = True
            cp2.font.color.rgb = theme["text_primary"]
            cp2.space_after = Pt(10)

            cp3 = ctf.add_paragraph()
            cp3.text = f"Competition: {competition}   |   Domain: {domain}   |   Theme: {theme['name']}"
            cp3.font.name = font_family
            cp3.font.size = Pt(13)
            cp3.font.color.rgb = theme["text_secondary"]
            continue

        # ==========================================
        # CASE 2: DEDICATED THANK YOU SLIDE (SLIDE N)
        # ==========================================
        if stype == "thank_you" or slide_index == len(slides) - 1:
            center_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(1.5), Inches(10.33), Inches(4.8))
            center_card.fill.solid()
            center_card.fill.fore_color.rgb = theme["card_bg"]
            center_card.line.color.rgb = theme["card_border"]
            center_card.line.width = Pt(2)

            ctf = center_card.text_frame
            ctf.word_wrap = True
            ctf.margin_top = Inches(0.8)

            p1 = ctf.paragraphs[0]
            p1.alignment = PP_ALIGN.CENTER
            p1.text = "THANK YOU"
            p1.font.name = font_family
            p1.font.size = Pt(50)
            p1.font.bold = True
            p1.font.color.rgb = theme["title"]
            p1.space_after = Pt(12)

            p2 = ctf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.text = project_title or "NOVA Differentiated Pitch"
            p2.font.name = font_family
            p2.font.size = Pt(22)
            p2.font.bold = True
            p2.font.color.rgb = theme["text_primary"]
            p2.space_after = Pt(8)

            p3 = ctf.add_paragraph()
            p3.alignment = PP_ALIGN.CENTER
            p3.text = f"Team: {formatted_team}"
            p3.font.name = font_family
            p3.font.size = Pt(16)
            p3.font.color.rgb = theme["text_secondary"]
            p3.space_after = Pt(16)

            p4 = ctf.add_paragraph()
            p4.alignment = PP_ALIGN.CENTER
            p4.text = "Questions & Pitch Discussion"
            p4.font.name = font_family
            p4.font.size = Pt(16)
            p4.font.italic = True
            p4.font.color.rgb = theme["accent"]
            continue

        # ==========================================
        # CONTENT SLIDES (SLIDES 2 TO N-1)
        # ==========================================
        # Common Header for Content Slides
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.73), Inches(0.8))
        ttf = title_box.text_frame
        ttf.word_wrap = True
        tp = ttf.paragraphs[0]
        tp.text = stitle
        tp.font.name = font_family
        tp.font.size = Pt(28)
        tp.font.bold = True
        tp.font.color.rgb = theme["title"]

        # ------------------------------------------
        # VISUAL LAYOUT 1: ARCHITECTURE / WORKFLOW
        # ------------------------------------------
        if stype == "architecture" or "architecture" in stitle.lower() or "workflow" in stitle.lower():
            steps = [
                ("1. USER & CLIENT", "Input & Challenge Request"),
                ("2. INTELLIGENCE ENGINE", f"{project_title or 'NOVA Core'} Logic"),
                ("3. EVIDENCE GROUNDING", "Web & Repository Indexing"),
                ("4. OUTPUT DECK", "Verified Differentiated Pitch")
            ]
            box_width = Inches(2.4)
            box_height = Inches(1.8)
            spacing = Inches(0.71)

            for idx, (step_title, step_desc) in enumerate(steps):
                left = Inches(0.8) + idx * (box_width + spacing)
                top = Inches(1.5)
                
                box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, box_width, box_height)
                box.fill.solid()
                box.fill.fore_color.rgb = theme["card_bg"]
                box.line.color.rgb = theme["card_border"]
                box.line.width = Pt(1.5)

                btf = box.text_frame
                btf.word_wrap = True
                btf.margin_top = Inches(0.3)
                btf.margin_left = Inches(0.15)
                btf.margin_right = Inches(0.15)

                bp1 = btf.paragraphs[0]
                bp1.text = step_title
                bp1.font.name = font_family
                bp1.font.size = Pt(12)
                bp1.font.bold = True
                bp1.font.color.rgb = theme["accent"]
                bp1.space_after = Pt(6)

                bp2 = btf.add_paragraph()
                bp2.text = step_desc
                bp2.font.name = font_family
                bp2.font.size = Pt(11)
                bp2.font.color.rgb = theme["text_primary"]

                # Add directional arrow connector between boxes
                if idx < len(steps) - 1:
                    arrow_left = left + box_width + Inches(0.15)
                    arrow_top = top + Inches(0.7)
                    arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, arrow_left, arrow_top, Inches(0.4), Inches(0.4))
                    arrow.fill.solid()
                    arrow.fill.fore_color.rgb = theme["accent"]
                    arrow.line.fill.background()

            # Supporting Bullets Container below architecture boxes
            body_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(3.7), Inches(11.73), Inches(3.2))
            body_card.fill.solid()
            body_card.fill.fore_color.rgb = theme["card_bg"]
            body_card.line.color.rgb = theme["card_border"]
            
            btf = body_card.text_frame
            btf.word_wrap = True
            btf.margin_left = Inches(0.3)
            btf.margin_top = Inches(0.3)

            for b_idx, bullet in enumerate(sbullets):
                bp = btf.add_paragraph() if b_idx > 0 else btf.paragraphs[0]
                bp.text = f"•   {bullet}"
                bp.font.name = font_family
                bp.font.size = Pt(15)
                bp.font.color.rgb = theme["text_primary"]
                bp.space_after = Pt(10)

        # ------------------------------------------
        # VISUAL LAYOUT 2: COMPARISON TABLE
        # ------------------------------------------
        elif stype == "comparison" or "comparison" in stitle.lower() or "competitive" in stitle.lower() or "gap" in stitle.lower():
            rows_cnt = min(len(sbullets) + 1, 5)
            table_shape = slide.shapes.add_table(rows_cnt, 3, Inches(0.8), Inches(1.5), Inches(11.73), Inches(5.3))
            table = table_shape.table

            table.columns[0].width = Inches(3.0)
            table.columns[1].width = Inches(4.36)
            table.columns[2].width = Inches(4.37)

            headers = ["Dimension / Focus", "Existing Market Norm", f"{project_title or 'NOVA Pitch'} Innovation"]
            for c_idx, htext in enumerate(headers):
                cell = table.cell(0, c_idx)
                cell.fill.solid()
                cell.fill.fore_color.rgb = theme["card_bg"]
                p = cell.text_frame.paragraphs[0]
                p.text = htext
                p.font.name = font_family
                p.font.size = Pt(13)
                p.font.bold = True
                p.font.color.rgb = theme["title"]

            for r_idx in range(1, rows_cnt):
                b_text = sbullets[r_idx - 1] if (r_idx - 1) < len(sbullets) else f"Key Feature #{r_idx}"
                cell0 = table.cell(r_idx, 0)
                cell0.fill.solid()
                cell0.fill.fore_color.rgb = theme["bg"]
                p0 = cell0.text_frame.paragraphs[0]
                p0.text = f"Feature Category #{r_idx}"
                p0.font.name = font_family
                p0.font.size = Pt(12)
                p0.font.bold = True
                p0.font.color.rgb = theme["accent"]

                cell1 = table.cell(r_idx, 1)
                cell1.fill.solid()
                cell1.fill.fore_color.rgb = theme["bg"]
                p1 = cell1.text_frame.paragraphs[0]
                p1.text = "Generic ungrounded templates & high manual friction."
                p1.font.name = font_family
                p1.font.size = Pt(12)
                p1.font.color.rgb = theme["text_secondary"]

                cell2 = table.cell(r_idx, 2)
                cell2.fill.solid()
                cell2.fill.fore_color.rgb = theme["card_bg"]
                p2 = cell2.text_frame.paragraphs[0]
                p2.text = b_text
                p2.font.name = font_family
                p2.font.size = Pt(12)
                p2.font.bold = True
                p2.font.color.rgb = theme["text_primary"]

        # ------------------------------------------
        # VISUAL LAYOUT 3: ROADMAP TIMELINE
        # ------------------------------------------
        elif stype == "roadmap" or "roadmap" in stitle.lower() or "implementation" in stitle.lower() or "timeline" in stitle.lower():
            phases = [
                ("PHASE 1: ARCHITECTURE", "Validate engine benchmark suite & core requirements."),
                ("PHASE 2: MVP ENGINE", "Build core candidate generator & evidence retrieval."),
                ("PHASE 3: AUDIT & TESTING", "Stress test scoring calibration & adversarial suite."),
                ("PHASE 4: SCALE & LAUNCH", "Deploy production API endpoints & pitch deck export.")
            ]
            box_width = Inches(2.6)
            box_height = Inches(1.8)
            spacing = Inches(0.44)

            for idx, (phase_title, phase_desc) in enumerate(phases):
                left = Inches(0.8) + idx * (box_width + spacing)
                top = Inches(1.5)
                
                box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, box_width, box_height)
                box.fill.solid()
                box.fill.fore_color.rgb = theme["card_bg"]
                box.line.color.rgb = theme["card_border"]
                box.line.width = Pt(1.5)

                btf = box.text_frame
                btf.word_wrap = True
                btf.margin_top = Inches(0.2)
                btf.margin_left = Inches(0.2)
                btf.margin_right = Inches(0.2)

                bp1 = btf.paragraphs[0]
                bp1.text = phase_title
                bp1.font.name = font_family
                bp1.font.size = Pt(11)
                bp1.font.bold = True
                bp1.font.color.rgb = theme["accent"]
                bp1.space_after = Pt(4)

                bp2 = btf.add_paragraph()
                bp2.text = phase_desc
                bp2.font.name = font_family
                bp2.font.size = Pt(11)
                bp2.font.color.rgb = theme["text_primary"]

            # Bullets Container
            body_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(3.7), Inches(11.73), Inches(3.2))
            body_card.fill.solid()
            body_card.fill.fore_color.rgb = theme["card_bg"]
            body_card.line.color.rgb = theme["card_border"]
            
            btf = body_card.text_frame
            btf.word_wrap = True
            btf.margin_left = Inches(0.3)
            btf.margin_top = Inches(0.3)

            for b_idx, bullet in enumerate(sbullets):
                bp = btf.add_paragraph() if b_idx > 0 else btf.paragraphs[0]
                bp.text = f"•   {bullet}"
                bp.font.name = font_family
                bp.font.size = Pt(15)
                bp.font.color.rgb = theme["text_primary"]
                bp.space_after = Pt(10)

        # ------------------------------------------
        # STANDARD INFORMATIONAL CONTENT SLIDE
        # ------------------------------------------
        else:
            body_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.73), Inches(5.3))
            body_card.fill.solid()
            body_card.fill.fore_color.rgb = theme["card_bg"]
            body_card.line.color.rgb = theme["card_border"]
            body_card.line.width = Pt(1.5)

            btf = body_card.text_frame
            btf.word_wrap = True
            btf.margin_left = Inches(0.4)
            btf.margin_right = Inches(0.4)
            btf.margin_top = Inches(0.4)

            for idx, bullet in enumerate(sbullets):
                bp = btf.add_paragraph() if idx > 0 else btf.paragraphs[0]
                bp.text = f"•   {bullet}"
                bp.font.name = font_family
                bp.font.size = Pt(17)
                bp.font.color.rgb = theme["text_primary"]
                bp.space_after = Pt(14)

            if slide_data.get("evidence_citation"):
                cp = btf.add_paragraph()
                cp.text = f"Evidence Citation: {slide_data.get('evidence_citation')}"
                cp.font.name = font_family
                cp.font.size = Pt(11)
                cp.font.italic = True
                cp.font.color.rgb = theme["accent"]
                cp.space_before = Pt(12)
                cp.font.italic = True
                cp.font.color.rgb = theme["accent"]
                cp.space_before = Pt(12)

    prs.save(output_filepath)
    return output_filepath

from backend.engine.scoring import score_candidate, batch_score_candidates

def process_pitch_pipeline(
    competition: str,
    domain: str,
    team_size: str,
    team_members: str = "Aarav, Riya, Karan, Meera",
    color_theme: str = "dark",
    slide_count: int = 10,
    focus: str = "technical",
    project_name: str = ""
) -> Dict[str, Any]:
    """
    Executes NOVA Pitch workflow with user team members, theme selection, and visual slides.
    1. Candidate Generation [1 Gemini Call]
    2. Evidence Retrieval & Batch Scoring [1 Gemini Call]
    3. Slide Generation [1 Gemini Call]
    TOTAL: ~2-3 Gemini Calls per submission.
    """
    context = f"Competition: {competition}. Domain: {domain}. Team Size: {team_size}. Team Members: {team_members}. Focus: {focus}"
    
    candidates = generate_candidates(context, domain_context="pitch", count=15)
    
    cand_with_evidence = []
    for cand in candidates:
        evidence = gather_evidence_for_candidate(cand["title"], cand.get("problem", ""), cand.get("proposed_mechanism", ""))
        cand_with_evidence.append({
            "candidate": cand,
            "evidence": evidence["all"]
        })
        
    scored = batch_score_candidates(cand_with_evidence)
    filtered = filter_candidates(scored)
    survivors = filtered["survivors"]
    
    top_item = survivors[0] if survivors else (scored[0] if scored else {"candidate": {"title": project_name or "NOVA Pitch", "problem": domain, "proposed_mechanism": "AI Pipeline"}, "evidence": []})
    cand = top_item["candidate"]
    evidence = top_item["evidence"]

    
    if project_name.strip():
        cand["title"] = project_name.strip()
        
    gap_usp = generate_gap_and_usp(cand, evidence)
    
    # Generate exact requested slide count with team members & color theme context
    slides = generate_dynamic_slides(
        cand,
        gap_usp,
        evidence,
        slide_count=slide_count,
        focus=focus,
        team_members=team_members,
        color_theme=color_theme
    )
    
    return {
        "status": "success",
        "concept": cand,
        "gap_analysis": gap_usp,
        "evidence": evidence,
        "requested_slide_count": slide_count,
        "actual_generated_slide_count": len(slides),
        "team_members": team_members,
        "color_theme": color_theme,
        "competition": competition,
        "domain": domain,
        "slides": slides
    }
