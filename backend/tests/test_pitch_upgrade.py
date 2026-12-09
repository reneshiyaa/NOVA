import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.modules.pitch import process_pitch_pipeline, create_pptx_file

def test_pitchathon_presentation_upgrade():
    print("=== TESTING PITCHATHON PRESENTATION UPGRADE ===")
    
    team_members = "Aarav, Riya, Karan, Meera"
    color_theme = "blue"
    slide_count = 8
    
    res = process_pitch_pipeline(
        competition="Global AI Hackathon",
        domain="Artificial Intelligence",
        team_size="4 members",
        team_members=team_members,
        color_theme=color_theme,
        slide_count=slide_count,
        focus="technical",
        project_name="Smart Campus Safety Protocol"
    )
    
    assert res.get("status") == "success", "Pitch pipeline failed!"
    slides = res.get("slides", [])
    assert len(slides) == slide_count, f"Expected {slide_count} slides, got {len(slides)}"
    
    print(f"Generated {len(slides)} slides successfully.")
    
    # Verify Slide 1 (Cover / Title)
    slide1 = slides[0]
    print(f"  Slide 1 Title: {slide1.get('title')}")
    assert slide1.get("slide_type") == "title", "Slide 1 is NOT title slide!"
    assert slide1.get("subtitle"), "Slide 1 missing tagline/subtitle!"
    print("  Slide 1 (Cover/Title) Verification Passed!")
    
    # Verify Slide 2 (Problem)
    slide2 = slides[1]
    print(f"  Slide 2 Title: {slide2.get('title')}")
    assert slide2.get("slide_type") == "problem", "Slide 2 is NOT problem slide!"
    assert len(slide2.get("bullets", [])) >= 4, "Slide 2 has fewer than 4 problem bullets!"
    print("  Slide 2 (Problem) Verification Passed!")
    
    # Verify Slide 8 (Thank You)
    slide_last = slides[-1]
    print(f"  Slide {slide_count} Title: {slide_last.get('title')}")
    assert slide_last.get("slide_type") == "thank_you", "Last slide is NOT thank_you slide!"
    assert "THANK YOU" in slide_last.get("title").upper(), "Last slide title does not say THANK YOU!"
    print("  Last Slide (Thank You) Verification Passed!")
    
    # Test PPTX file creation for all pastel themes
    themes = ["pink", "green", "purple", "blue", "peach", "minimal"]
    temp_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../scratch"))
    os.makedirs(temp_dir, exist_ok=True)
    
    for theme in themes:
        out_file = os.path.join(temp_dir, f"test_deck_{theme}.pptx")
        path = create_pptx_file(
            project_title="Smart Campus Safety Protocol",
            slides=slides,
            output_filepath=out_file,
            team_members=team_members,
            color_theme=theme,
            competition="Global AI Hackathon",
            domain="Artificial Intelligence"
        )
        assert os.path.exists(path), f"PPTX file for theme {theme} was not created!"
        file_size = os.path.getsize(path)
        assert file_size > 10000, f"PPTX file size too small: {file_size} bytes"
        print(f"  Theme '{theme}' PPTX exported successfully ({file_size} bytes).")
        
    print("ALL PITCHATHON PRESENTATION UPGRADE TESTS PASSED!")

if __name__ == "__main__":
    test_pitchathon_presentation_upgrade()
