import os
import json
import re
from werkzeug.datastructures import FileStorage
from gemini_client import gemini_client

def extract_text_from_file(file_obj):
    """
    Extract text content from uploaded file (FileStorage object)
    Supports TXT, PDF, DOC, DOCX files
    """
    try:
        filename = file_obj.filename.lower()
        
        if filename.endswith('.txt'):
            # Handle text files
            content = file_obj.read().decode('utf-8', errors='ignore')
            file_obj.seek(0)  # Reset file pointer
            return content
            
        elif filename.endswith('.pdf'):
            # Handle PDF files
            try:
                import PyPDF2
                from io import BytesIO
                
                pdf_content = file_obj.read()
                file_obj.seek(0)  # Reset file pointer
                
                pdf_reader = PyPDF2.PdfReader(BytesIO(pdf_content))
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
            except ImportError:
                return "PDF processing requires PyPDF2. Install with: pip install PyPDF2"
                
        elif filename.endswith(('.doc', '.docx')):
            # Handle Word documents
            try:
                from docx import Document
                from io import BytesIO
                
                doc_content = file_obj.read()
                file_obj.seek(0)  # Reset file pointer
                
                doc = Document(BytesIO(doc_content))
                text = ""
                for paragraph in doc.paragraphs:
                    text += paragraph.text + "\n"
                return text
            except ImportError:
                return "Word document processing requires python-docx. Install with: pip install python-docx"
        else:
            # Try to read as text for unknown file types
            content = file_obj.read().decode('utf-8', errors='ignore')
            file_obj.seek(0)  # Reset file pointer
            return content
            
    except Exception as e:
        return f"Error extracting text from file: {str(e)}"

def clean_json_response(response_text):
    """
    Clean and fix common JSON formatting issues from AI responses
    """
    # Remove markdown formatting
    response_text = response_text.strip()
    if response_text.startswith('```json'):
        response_text = response_text[7:]
    if response_text.endswith('```'):
        response_text = response_text[:-3]
    response_text = response_text.strip()
    
    # Fix common JSON issues
    # Remove trailing commas before closing brackets/braces
    response_text = re.sub(r',(\s*[}\]])', r'\1', response_text)
    
    # Fix unterminated strings by finding and completing them
    lines = response_text.split('\n')
    fixed_lines = []
    
    for line in lines:
        # If line has an opening quote but no closing quote, add it
        if line.count('"') % 2 != 0 and not line.strip().endswith(','):
            # Find the last quote position
            last_quote = line.rfind('"')
            if last_quote != -1:
                # Check if this is a key or value
                before_quote = line[:last_quote]
                after_quote = line[last_quote+1:]
                
                # If there's content after the quote, close the string
                if after_quote.strip() and not after_quote.strip().startswith(':'):
                    line = before_quote + '"' + after_quote.replace('"', '\\"') + '"'
                else:
                    line = line + '"'
        
        fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)

def parse_resume(resume_input):
    """
    Parse resume content from various sources with improved error handling
    """
    try:
        # Handle FileStorage object (from Flask file upload)
        if isinstance(resume_input, FileStorage):
            resume_text = extract_text_from_file(resume_input)
            if resume_text.startswith("Error") or "requires" in resume_text:
                return {"error": resume_text}
                
        # Handle file path string
        elif isinstance(resume_input, str) and os.path.isfile(resume_input):
            with open(resume_input, "r", encoding="utf-8", errors="ignore") as f:
                resume_text = f.read()
                
        # Handle raw text string
        elif isinstance(resume_input, str):
            resume_text = resume_input
            
        else:
            return {"error": "Invalid resume input type"}

        # Check if we have valid text content
        if not resume_text or len(resume_text.strip()) < 10:
            return {"error": "Resume content is empty or too short"}

        # More specific prompt for better parsing
        prompt = f"""
You are an expert resume parser. Extract information from this resume and return ONLY a valid JSON object.

IMPORTANT: 
- Return ONLY valid JSON, no explanations or markdown
- Ensure all strings are properly quoted and terminated
- Use double quotes for all JSON strings
- Do not include any text outside the JSON object

Resume text:
{resume_text[:2000]}...
For skills section, extract from sections like skills, interests, tech stack used in projects like that dont miss any skills
Extract and return JSON with this EXACT structure:
{{
    "skills": ["skill1", "skill2", "skill3"],
    "projects": [
        {{
            "title": "Project Name",
            "description": "Brief description",
            "technologies": ["tech1", "tech2"]
        }}
    ],
    "experience": [
        {{
            "company": "Company Name",
            "position": "Job Title",
            "duration": "Time period",
            "responsibilities": ["task1", "task2"]
        }}
    ],
    "education": [
        {{
            "institution": "School/University",
            "degree": "Degree Name",
            "year": "Year or period"
        }}
    ],
    "certifications": ["cert1", "cert2"],
    "summary": "Professional summary"
}}

Return only the JSON object:
"""

        print("Parsing resume with enhanced error handling...")
        parsed_json_text = gemini_client.generate_text(prompt, max_tokens=1500)
        
        # Clean the response
        cleaned_response = clean_json_response(parsed_json_text)
        
        try:
            parsed_data = json.loads(cleaned_response)
            
            # Validate and ensure required fields exist
            required_fields = ["skills", "projects", "experience", "education", "certifications", "summary"]
            for field in required_fields:
                if field not in parsed_data:
                    parsed_data[field] = [] if field != "summary" else ""
            
            # Ensure skills is a list of strings
            if isinstance(parsed_data["skills"], list):
                parsed_data["skills"] = [str(skill).strip() for skill in parsed_data["skills"] if skill]
            
            print(f"Successfully parsed resume with {len(parsed_data['skills'])} skills")
            return parsed_data
            
        except json.JSONDecodeError as je:
            print(f"JSON decode error: {je}")
            print(f"Cleaned response: {cleaned_response[:500]}...")
            
            # Try to extract skills manually from the response
            skills = extract_skills_manually(parsed_json_text, resume_text)
            
            # Fallback structure with manually extracted skills
            return {
                "skills": skills,
                "projects": extract_projects_manually(resume_text),
                "experience": extract_experience_manually(resume_text),
                "education": extract_education_manually(resume_text),
                "certifications": [],
                "summary": resume_text[:300] + "..." if len(resume_text) > 300 else resume_text,
                "parsing_note": "Used fallback parsing due to JSON error"
            }

    except Exception as e:
        print(f"Error in parse_resume: {str(e)}")
        return {"error": f"Failed to parse resume: {str(e)}"}

def extract_skills_manually(ai_response, resume_text):
    """
    Manually extract skills from AI response or resume text
    """
    skills = []
    
    # Try to extract from AI response first
    try:
        # Look for skills array in the response
        skills_match = re.search(r'"skills"\s*:\s*\[(.*?)\]', ai_response, re.DOTALL | re.IGNORECASE)
        if skills_match:
            skills_text = skills_match.group(1)
            # Extract quoted strings
            skill_matches = re.findall(r'"([^"]+)"', skills_text)
            skills.extend(skill_matches)
    except:
        pass
    
    # If no skills found, extract from resume text directly
    if not skills:
        common_skills = [
            'Python', 'Java', 'JavaScript', 'SQL', 'HTML', 'CSS', 'React', 'Node.js', 'Flask',
            'Django', 'AWS', 'MySQL', 'MongoDB', 'Git', 'Docker', 'Kubernetes', 'Linux',
            'Machine Learning', 'Data Science', 'AI', 'TensorFlow', 'Keras', 'OpenCV',
            'RESTful APIs', 'DBMS', 'Data Structures', 'OOP', 'OOPS', 'Algorithms', 'DSA',
            'Cloud Computing', 'Serverless', 'Microservices', 'CI/CD', 'DevOps'
        ]
        
        resume_lower = resume_text.lower()
        for skill in common_skills:
            if skill.lower() in resume_lower:
                skills.append(skill)
    
    return list(set(skills))  # Remove duplicates

def extract_projects_manually(resume_text):
    """Extract projects manually from resume text"""
    projects = []
    
    # Look for project sections
    project_patterns = [
        r'projects?\s*:?\s*(.*?)(?=experience|education|skills|$)',
        r'(built|developed|created|implemented).*?(?=\.|$)'
    ]
    
    for pattern in project_patterns:
        matches = re.findall(pattern, resume_text, re.IGNORECASE | re.DOTALL)
        for match in matches[:3]:  # Limit to 3 projects
            if len(match.strip()) > 20:
                projects.append({
                    "title": f"Project {len(projects) + 1}",
                    "description": match.strip()[:200] + "...",
                    "technologies": []
                })
    
    return projects

def extract_experience_manually(resume_text):
    """Extract experience manually from resume text"""
    experience = []
    
    # Look for experience patterns
    exp_patterns = [
        r'(intern|engineer|developer|analyst).*?(\d{4}.*?\d{4})',
        r'experience\s*:?\s*(.*?)(?=projects|education|skills|$)'
    ]
    
    for pattern in exp_patterns:
        matches = re.findall(pattern, resume_text, re.IGNORECASE | re.DOTALL)
        for match in matches[:2]:  # Limit to 2 experiences
            if isinstance(match, tuple):
                position, duration = match
                experience.append({
                    "company": "Company",
                    "position": position.strip(),
                    "duration": duration.strip(),
                    "responsibilities": []
                })
    
    return experience

def extract_education_manually(resume_text):
    """Extract education manually from resume text"""
    education = []
    
    # Look for education patterns
    edu_patterns = [
        r'(b\.?tech|m\.?tech|b\.?sc|m\.?sc|bachelor|master|degree).*?(\d{4})',
        r'(university|college|institute).*?(\d{4})'
    ]
    
    for pattern in edu_patterns:
        matches = re.findall(pattern, resume_text, re.IGNORECASE)
        for match in matches[:2]:  # Limit to 2 education entries
            if isinstance(match, tuple):
                degree, year = match
                education.append({
                    "institution": "Institution",
                    "degree": degree.strip(),
                    "year": year.strip()
                })
    
    return education

def parse_jd(jd_text):
    """
    Parse job description with improved error handling
    """
    try:
        if not jd_text or len(jd_text.strip()) < 10:
            return {"error": "Job description is empty or too short"}

        prompt = f"""
You are an expert job description parser. Extract information and return ONLY a valid JSON object.

IMPORTANT: 
- Return ONLY valid JSON, no explanations or markdown
- Ensure all strings are properly quoted and terminated
- Use double quotes for all JSON strings

Job description:
{jd_text}

Extract and return JSON with this EXACT structure:
{{
    "position": "Job Title",
    "skills": ["skill1", "skill2", "skill3"],
    "responsibilities": ["responsibility1", "responsibility2"],
    "qualifications": ["qualification1", "qualification2"]
}}

Return only the JSON object:
"""

        parsed_json_text = gemini_client.generate_text(prompt, max_tokens=800)
        
        # Clean the response
        cleaned_response = clean_json_response(parsed_json_text)

        try:
            parsed_data = json.loads(cleaned_response)
            
            # Validate required fields
            required_fields = ["position", "skills", "responsibilities", "qualifications"]
            for field in required_fields:
                if field not in parsed_data:
                    parsed_data[field] = "" if field == "position" else []
            
            # Extract skills manually if needed
            if not parsed_data["skills"]:
                parsed_data["skills"] = extract_jd_skills_manually(jd_text)
            
            print(f"Successfully parsed JD with {len(parsed_data['skills'])} required skills")
            return parsed_data
            
        except json.JSONDecodeError as je:
            print(f"JSON decode error in JD parsing: {je}")
            
            # Fallback manual extraction
            return {
                "position": "Software Developer",
                "skills": extract_jd_skills_manually(jd_text),
                "responsibilities": extract_jd_responsibilities_manually(jd_text),
                "qualifications": extract_jd_qualifications_manually(jd_text),
                "parsing_note": "Used fallback parsing due to JSON error"
            }

    except Exception as e:
        print(f"Error in parse_jd: {str(e)}")
        return {"error": f"Failed to parse job description: {str(e)}"}

def extract_jd_skills_manually(jd_text):
    """Manually extract skills from job description"""
    skills = []
    jd_lower = jd_text.lower()
    
    # Common technical skills to look for
    skill_keywords = [
        'python', 'java', 'javascript', 'sql', 'html', 'css', 'react', 'node.js',
        'flask', 'django', 'aws', 'mysql', 'mongodb', 'git', 'docker', 'kubernetes',
        'machine learning', 'ai', 'data science', 'restful apis', 'rest apis', 'api',
        'cloud', 'serverless', 'microservices', 'devops', 'ci/cd',
        'data structures', 'dsa', 'algorithms', 'oop', 'oops', 'object oriented',
        'dbms', 'database', 'rdbms', 'web services', 'web development'
    ]
    
    for skill in skill_keywords:
        if skill in jd_lower:
            # Capitalize properly
            if skill == 'dsa':
                skills.append('Data Structures and Algorithms')
            elif skill == 'oop' or skill == 'oops':
                skills.append('Object-Oriented Programming')
            elif skill == 'restful apis' or skill == 'rest apis':
                skills.append('RESTful APIs')
            elif skill == 'rdbms':
                skills.append('RDBMS')
            elif skill == 'dbms':
                skills.append('DBMS')
            else:
                skills.append(skill.title())
    
    return list(set(skills))  # Remove duplicates

def extract_jd_responsibilities_manually(jd_text):
    """Extract responsibilities from JD"""
    responsibilities = []
    lines = jd_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if len(line) > 20 and ('develop' in line.lower() or 'implement' in line.lower() or 'work' in line.lower()):
            responsibilities.append(line)
    
    return responsibilities[:3]  # Limit to 3

def extract_jd_qualifications_manually(jd_text):
    """Extract qualifications from JD"""
    qualifications = []
    lines = jd_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if len(line) > 10 and ('experience' in line.lower() or 'knowledge' in line.lower() or 'understanding' in line.lower()):
            qualifications.append(line)
    
    return qualifications[:3]  # Limit to 3