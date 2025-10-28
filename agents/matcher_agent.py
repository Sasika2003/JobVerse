import json
from gemini_client import gemini_client

def normalize_skill(skill):
    """Normalize skill names for better matching"""
    skill = skill.lower().strip()
    
    # Create mappings for common skill variations
    skill_mappings = {
        'dsa': 'data structures and algorithms',
        'data structures': 'data structures and algorithms',
        'algorithms': 'data structures and algorithms',
        'oop': 'object-oriented programming',
        'oops': 'object-oriented programming',
        'object oriented': 'object-oriented programming',
        'rest api': 'restful apis',
        'rest apis': 'restful apis',
        'api': 'restful apis',
        'web services': 'restful apis',
        'js': 'javascript',
        'html5': 'html',
        'css3': 'css',
        'mysql': 'rdbms',
        'postgresql': 'rdbms',
        'sql server': 'rdbms',
        'oracle': 'rdbms',
        'database': 'rdbms',
        'aws': 'cloud',
        'azure': 'cloud',
        'gcp': 'cloud',
        'google cloud': 'cloud',
        'cloud computing': 'cloud'
    }
    
    return skill_mappings.get(skill, skill)

def calculate_skill_similarity(resume_skill, jd_skill):
    """Calculate similarity between two skills"""
    resume_skill_norm = normalize_skill(resume_skill)
    jd_skill_norm = normalize_skill(jd_skill)
    
    # Exact match after normalization
    if resume_skill_norm == jd_skill_norm:
        return 1.0
    
    # Partial match - check if one contains the other
    if resume_skill_norm in jd_skill_norm or jd_skill_norm in resume_skill_norm:
        return 0.8
    
    # Check for common keywords
    resume_words = set(resume_skill_norm.split())
    jd_words = set(jd_skill_norm.split())
    
    if resume_words & jd_words:  # If there's any common word
        overlap = len(resume_words & jd_words)
        total = len(resume_words | jd_words)
        return overlap / total * 0.6
    
    return 0.0

def match_resume_jd(resume_data, jd_data):
    """
    Enhanced matching algorithm with better skill matching logic
    """
    try:
        print("Starting enhanced resume-JD matching...")
        
        # Extract data safely
        resume_skills = resume_data.get('skills', [])
        resume_experience = resume_data.get('experience', [])
        resume_projects = resume_data.get('projects', [])
        resume_education = resume_data.get('education', [])
        resume_certifications = resume_data.get('certifications', [])
        
        jd_position = jd_data.get('position', 'Not specified')
        jd_skills = jd_data.get('skills', [])
        jd_responsibilities = jd_data.get('responsibilities', [])
        jd_qualifications = jd_data.get('qualifications', [])

        print(f"Resume skills: {resume_skills}")
        print(f"JD skills: {jd_skills}")
        
        # Perform detailed skill matching
        matched_skills = []
        missing_skills = []
        skill_scores = []
        
        # Check each JD skill against resume skills
        for jd_skill in jd_skills:
            best_match = None
            best_score = 0.0
            
            for resume_skill in resume_skills:
                similarity = calculate_skill_similarity(resume_skill, jd_skill)
                if similarity > best_score:
                    best_score = similarity
                    best_match = resume_skill
            
            if best_score >= 0.6:  # Threshold for considering it a match
                matched_skills.append({
                    "skill": jd_skill,
                    "matched_with": best_match,
                    "proficiency_level": "intermediate" if best_score >= 0.8 else "basic",
                    "relevance_score": int(best_score * 10)
                })
                skill_scores.append(best_score)
            else:
                missing_skills.append({
                    "skill": jd_skill,
                    "importance": "high",
                    "learning_priority": 1,
                    "suggested_resources": f"Focus on learning {jd_skill} through online courses"
                })
        
        # Calculate overall match score
        if jd_skills:
            skill_match_score = sum(skill_scores) / len(jd_skills) * 100
        else:
            skill_match_score = 50  # Default if no skills specified
        
        # Adjust score based on experience and projects
        experience_bonus = min(len(resume_experience) * 10, 20)
        project_bonus = min(len(resume_projects) * 5, 15)
        
        overall_score = min(int(skill_match_score + experience_bonus + project_bonus), 100)
        
        print(f"Calculated match score: {overall_score}%")
        print(f"Matched skills: {len(matched_skills)}")
        print(f"Missing skills: {len(missing_skills)}")
        
        # Enhanced analysis using AI for additional insights
        try:
            ai_analysis = get_ai_enhanced_analysis(resume_data, jd_data, matched_skills, missing_skills)
        except Exception as e:
            print(f"AI analysis failed: {str(e)}")
            ai_analysis = {}
        
        # Build comprehensive result
        result = {
            "overall_match_score": overall_score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "matched_projects": analyze_project_relevance(resume_projects, jd_skills),
            "experience_analysis": {
                "years_matching": len(resume_experience),
                "role_alignment": "good" if len(resume_experience) > 0 else "limited",
                "industry_match": "partial"
            },
            "education_match": {
                "degree_relevance": "high" if resume_education else "not specified",
                "additional_certifications_needed": []
            },
            "recommendations": generate_recommendations(matched_skills, missing_skills, overall_score),
            "interview_focus_areas": [skill["skill"] for skill in matched_skills[:3]],
            "strengths": [skill["skill"] for skill in matched_skills],
            "improvement_areas": [skill["skill"] for skill in missing_skills[:3]]
        }
        
        # Merge AI analysis if available
        if ai_analysis:
            result.update(ai_analysis)
        
        return result
        
    except Exception as e:
        print(f"Error in match_resume_jd: {str(e)}")
        return _basic_fallback_matching(resume_data, jd_data)

def analyze_project_relevance(projects, jd_skills):
    """Analyze how relevant projects are to job requirements"""
    matched_projects = []
    
    for project in projects:
        technologies = project.get('technologies', [])
        description = project.get('description', '')
        
        relevance_score = 0
        matching_techs = []
        
        # Check if project technologies match JD skills
        for tech in technologies:
            for jd_skill in jd_skills:
                if calculate_skill_similarity(tech, jd_skill) >= 0.6:
                    matching_techs.append(tech)
                    relevance_score += 1
        
        if matching_techs or relevance_score > 0:
            relevance = "high" if relevance_score >= 2 else "medium" if relevance_score == 1 else "low"
            matched_projects.append({
                "project_title": project.get('title', 'Unnamed Project'),
                "relevance": relevance,
                "matching_technologies": matching_techs,
                "business_impact": "Demonstrates practical application of required skills"
            })
    
    return matched_projects

def generate_recommendations(matched_skills, missing_skills, overall_score):
    """Generate actionable recommendations based on analysis"""
    recommendations = []
    
    if overall_score < 50:
        recommendations.append({
            "category": "skills",
            "priority": "high",
            "action": f"Focus on acquiring the top missing skills: {', '.join([s['skill'] for s in missing_skills[:3]])}",
            "timeline": "1-3 months"
        })
    
    if missing_skills:
        recommendations.append({
            "category": "skills",
            "priority": "medium",
            "action": f"Strengthen expertise in {missing_skills[0]['skill']} through practical projects",
            "timeline": "immediate"
        })
    
    if matched_skills:
        recommendations.append({
            "category": "interview",
            "priority": "medium", 
            "action": f"Prepare examples demonstrating {', '.join([s['skill'] for s in matched_skills[:2]])}",
            "timeline": "immediate"
        })
    
    return recommendations

def get_ai_enhanced_analysis(resume_data, jd_data, matched_skills, missing_skills):
    """Get additional AI-powered insights"""
    try:
        prompt = f"""
Provide brief additional insights for this resume-job match analysis:

MATCHED SKILLS: {[s['skill'] for s in matched_skills]}
MISSING SKILLS: {[s['skill'] for s in missing_skills]}
JD POSITION: {jd_data.get('position', '')}

Provide only JSON with:
- "key_insight": one sentence about the match
- "top_recommendation": one specific action to improve match
- "interview_tip": one interview preparation tip

Keep response under 200 characters total. JSON only:
"""
        
        response = gemini_client.generate_text(prompt, max_tokens=300)
        
        # Clean and parse response
        response = response.strip()
        if response.startswith('```json'):
            response = response[7:]
        if response.endswith('```'):
            response = response[:-3]
        response = response.strip()
        
        try:
            return json.loads(response)
        except:
            return {}
            
    except Exception as e:
        print(f"AI enhanced analysis error: {str(e)}")
        return {}

def _basic_fallback_matching(resume_data, jd_data):
    """Basic fallback matching when AI fails"""
    resume_skills = resume_data.get('skills', [])
    jd_skills = jd_data.get('skills', [])
    
    matched_skills = []
    missing_skills = []
    
    # Simple matching
    for jd_skill in jd_skills:
        found_match = False
        for resume_skill in resume_skills:
            if calculate_skill_similarity(resume_skill, jd_skill) >= 0.6:
                matched_skills.append({
                    "skill": jd_skill,
                    "matched_with": resume_skill,
                    "proficiency_level": "intermediate",
                    "relevance_score": 8
                })
                found_match = True
                break
        
        if not found_match:
            missing_skills.append({
                "skill": jd_skill,
                "importance": "high",
                "learning_priority": 1,
                "suggested_resources": f"Learn {jd_skill} through online resources"
            })
    
    # Calculate basic match score
    if jd_skills:
        match_score = int((len(matched_skills) / len(jd_skills)) * 100)
    else:
        match_score = 50
    
    print(f"Fallback matching - Score: {match_score}%")
    
    return {
        "overall_match_score": match_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matched_projects": [],
        "experience_analysis": {
            "years_matching": len(resume_data.get('experience', [])),
            "role_alignment": "fair",
            "industry_match": "partial"
        },
        "education_match": {
            "degree_relevance": "medium",
            "additional_certifications_needed": []
        },
        "recommendations": [
            {
                "category": "skills",
                "priority": "high",
                "action": f"Focus on missing skills: {', '.join([s['skill'] for s in missing_skills[:3]])}",
                "timeline": "1-3 months"
            }
        ],
        "interview_focus_areas": [skill['skill'] for skill in matched_skills[:3]],
        "strengths": [skill['skill'] for skill in matched_skills],
        "improvement_areas": [skill['skill'] for skill in missing_skills[:3]],
        "parsing_note": "Basic matching algorithm used"
    }