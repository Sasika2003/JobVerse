import os
import json
from datetime import datetime
from gemini_client import gemini_client

# Ensure output directories exist
os.makedirs("outputs", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

def generate_resume(resume_data, jd_data, original_filename=None):
    """
    Generate an enhanced, tailored resume based on job requirements
    """
    try:
        # Extract comprehensive data
        current_skills = resume_data.get('skills', [])
        experience = resume_data.get('experience', [])
        projects = resume_data.get('projects', [])
        education = resume_data.get('education', [])
        certifications = resume_data.get('certifications', [])
        summary = resume_data.get('summary', '')
        
        jd_position = jd_data.get('position', 'Target Position')
        jd_skills = jd_data.get('skills', [])
        jd_responsibilities = jd_data.get('responsibilities', [])
        jd_qualifications = jd_data.get('qualifications', [])

        prompt = f"""
You are an expert resume writer and career coach. Create a comprehensive, ATS-optimized resume tailored for the specific job.

CURRENT CANDIDATE PROFILE:
Summary: {summary}
Skills: {current_skills}
Experience: {experience}
Projects: {projects}
Education: {education}
Certifications: {certifications}

TARGET JOB:
Position: {jd_position}
Required Skills: {jd_skills}
Key Responsibilities: {jd_responsibilities}
Qualifications: {jd_qualifications}

Create a professional, enhanced resume with the following structure:

PROFESSIONAL SUMMARY
[Write a compelling 3-4 line summary that highlights relevant experience and aligns with the target role]

CORE COMPETENCIES
[List skills in order of relevance to the job, including both current skills and suggested additions]

PROFESSIONAL EXPERIENCE
[Enhance existing experience descriptions with quantified achievements and relevant keywords]

KEY PROJECTS
[Highlight projects most relevant to the target role with business impact]

EDUCATION & CERTIFICATIONS
[Present education and certifications, suggesting additional relevant certifications]

RECOMMENDED ADDITIONS
[Suggest specific improvements and missing elements]

Guidelines:
- Use action verbs and quantified achievements
- Include relevant keywords from job description
- Maintain professional formatting
- Highlight transferable skills
- Suggest realistic skill additions
- Focus on results and impact
- Make it ATS-friendly

Write the complete enhanced resume content:
"""

        print("Generating enhanced resume...")
        enhanced_resume = gemini_client.generate_text(prompt, max_tokens=1500)
        
        # Save the enhanced resume
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save to outputs folder
        output_path = f"outputs/enhanced_resume_{timestamp}.txt"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(enhanced_resume)
            f.write("\n\n" + "="*50)
            f.write(f"\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            f.write(f"\nTarget Position: {jd_position}")
            f.write("\n" + "="*50)
        
        # Also save as generic name for easy access
        with open("outputs/resume.txt", "w", encoding="utf-8") as f:
            f.write(enhanced_resume)
        
        # If original filename provided, create enhanced version in uploads folder
        if original_filename:
            name, ext = os.path.splitext(original_filename)
            enhanced_filename = f"{name}_enhanced_{timestamp}.txt"
            enhanced_path = os.path.join("uploads", enhanced_filename)
            
            with open(enhanced_path, "w", encoding="utf-8") as f:
                f.write(enhanced_resume)
                f.write(f"\n\nOriginal file: {original_filename}")
                f.write(f"\nEnhanced on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"Enhanced resume saved to: {output_path}")
        return enhanced_resume
        
    except Exception as e:
        print(f"Error generating resume: {str(e)}")
        return f"Error generating enhanced resume: {str(e)}"

def generate_cover_letter(resume_data, jd_data):
    """
    Generate a personalized, compelling cover letter
    """
    try:
        # Extract relevant information
        skills = resume_data.get('skills', [])
        experience = resume_data.get('experience', [])
        projects = resume_data.get('projects', [])
        summary = resume_data.get('summary', '')
        
        position = jd_data.get('position', 'the position')
        company = jd_data.get('company', 'your company')  # Extract company name if available
        jd_skills = jd_data.get('skills', [])
        responsibilities = jd_data.get('responsibilities', [])

        prompt = f"""
You are a professional cover letter writer. Create a compelling, personalized cover letter.

CANDIDATE INFORMATION:
Professional Summary: {summary}
Key Skills: {skills}
Experience Highlights: {experience}
Notable Projects: {projects}

JOB DETAILS:
Position: {position}
Company: {company}
Required Skills: {jd_skills}
Key Responsibilities: {responsibilities}

Write a professional cover letter with this structure:

[Date]

Dear Hiring Manager,

OPENING PARAGRAPH:
[Express genuine interest in the specific role and company, mention how you learned about the position]

BODY PARAGRAPH 1:
[Highlight your most relevant experience and achievements that directly align with the job requirements]

BODY PARAGRAPH 2:
[Showcase specific skills, projects, or accomplishments that demonstrate your value proposition]

BODY PARAGRAPH 3:
[Show knowledge of the company/role and explain why you're excited about this opportunity]

CLOSING PARAGRAPH:
[Professional closing with call to action]

Sincerely,
[Your Name]

Guidelines:
- Be specific and quantify achievements where possible
- Show enthusiasm and cultural fit
- Address key requirements from the job description
- Keep it concise (3-4 paragraphs max)
- Use professional yet engaging tone
- Include relevant keywords naturally
- Avoid generic templates

Generate the complete cover letter:
"""

        print("Generating personalized cover letter...")
        cover_letter = gemini_client.generate_text(prompt, max_tokens=1200)
        
        # Save cover letter with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        output_path = f"outputs/cover_letter_{timestamp}.txt"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(cover_letter)
            f.write("\n\n" + "="*50)
            f.write(f"\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            f.write(f"\nTarget Position: {position}")
            f.write("\n" + "="*50)
        
        # Also save as generic name
        with open("outputs/cover_letter.txt", "w", encoding="utf-8") as f:
            f.write(cover_letter)
        
        print(f"Cover letter saved to: {output_path}")
        return cover_letter
        
    except Exception as e:
        print(f"Error generating cover letter: {str(e)}")
        return f"Error generating cover letter: {str(e)}"

def generate_skills_improvement_plan(resume_data, jd_data, match_results):
    """
    Generate a detailed skill improvement and learning plan
    """
    try:
        missing_skills = match_results.get('missing_skills', [])
        recommendations = match_results.get('recommendations', [])
        
        prompt = f"""
You are a career development expert. Create a detailed skill improvement plan.

CURRENT SKILLS: {resume_data.get('skills', [])}
MISSING SKILLS: {[skill['skill'] for skill in missing_skills]}
JOB REQUIREMENTS: {jd_data.get('skills', [])}

Create a structured learning plan with:

IMMEDIATE PRIORITIES (0-1 month):
[List 2-3 most critical skills to develop first]

SHORT-TERM GOALS (1-3 months):
[Additional skills and certifications to pursue]

LONG-TERM DEVELOPMENT (3-6 months):
[Advanced skills and specializations]

For each skill, provide:
- Specific learning resources (courses, books, platforms)
- Practical projects to build experience
- Time investment required
- Skill level to achieve

Format as a clear, actionable plan.
"""
        
        improvement_plan = gemini_client.generate_text(prompt, max_tokens=1000)
        
        # Save improvement plan
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"outputs/improvement_plan_{timestamp}.txt"
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("PERSONALIZED SKILL IMPROVEMENT PLAN\n")
            f.write("="*50 + "\n\n")
            f.write(improvement_plan)
            f.write(f"\n\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return improvement_plan
        
    except Exception as e:
        print(f"Error generating improvement plan: {str(e)}")
        return f"Error generating improvement plan: {str(e)}"

def generate_linkedin_optimization(resume_data, jd_data):
    """
    Generate LinkedIn profile optimization suggestions
    """
    try:
        prompt = f"""
You are a LinkedIn optimization expert. Provide specific suggestions to optimize the LinkedIn profile.

CURRENT PROFILE DATA:
Skills: {resume_data.get('skills', [])}
Experience: {resume_data.get('experience', [])}
Summary: {resume_data.get('summary', '')}

TARGET ROLE: {jd_data.get('position', '')}
REQUIRED SKILLS: {jd_data.get('skills', [])}

Provide optimization suggestions for:

1. HEADLINE OPTIMIZATION
[Create 2-3 compelling headline options]

2. SUMMARY SECTION
[Write an engaging professional summary]

3. SKILLS SECTION
[Prioritize skills and suggest additions]

4. EXPERIENCE DESCRIPTIONS
[Enhance current experience with keywords and achievements]

5. CONTENT STRATEGY
[Suggest post topics and engagement strategies]

Make suggestions specific, actionable, and keyword-rich.
"""
        
        linkedin_optimization = gemini_client.generate_text(prompt, max_tokens=1000)
        
        # Save LinkedIn suggestions
        with open("outputs/linkedin_optimization.txt", "w", encoding="utf-8") as f:
            f.write("LINKEDIN PROFILE OPTIMIZATION GUIDE\n")
            f.write("="*50 + "\n\n")
            f.write(linkedin_optimization)
        
        return linkedin_optimization
        
    except Exception as e:
        print(f"Error generating LinkedIn optimization: {str(e)}")
        return f"Error generating LinkedIn optimization: {str(e)}"