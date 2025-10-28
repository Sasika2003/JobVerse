from flask import Flask, render_template, request, session, redirect, send_file, flash, jsonify
from agents.parser_agent import parse_resume, parse_jd
from agents.matcher_agent import match_resume_jd
from agents.generator_agent import generate_resume, generate_cover_letter, generate_skills_improvement_plan, generate_linkedin_optimization
from agents.question_agent import generate_questions, generate_adaptive_question, generate_domain_specific_questions
from agents.simulator_agent import InterviewSimulator, next_question
from agents.feedback_agent import provide_feedback, provide_progressive_feedback, analyze_communication_patterns

import os
import json
import traceback
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = "SUPERSECRETKEY_RESUME_MATCHER_2024"
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Allowed file extensions
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx'}

# In-memory storage for session data (use Redis in production)
session_store = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def log_activity(activity, details=""):
    """Log application activities for monitoring"""
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {activity}: {details}\n"
        
        with open("outputs/activity_log.txt", "a", encoding="utf-8") as f:
            f.write(log_entry)
    except Exception as e:
        print(f"Logging error: {str(e)}")

def get_session_id():
    """Get or create session ID"""
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    return session['session_id']

def save_session_data(key, data):
    """Save data to session store"""
    session_id = get_session_id()
    if session_id not in session_store:
        session_store[session_id] = {}
    session_store[session_id][key] = data

def get_session_data(key, default=None):
    """Get data from session store"""
    session_id = get_session_id()
    if session_id in session_store and key in session_store[session_id]:
        return session_store[session_id][key]
    return default

def clear_session_data():
    """Clear all session data"""
    session_id = get_session_id()
    if session_id in session_store:
        del session_store[session_id]
    session.clear()

def save_to_file(data, filename):
    """Save data to file for persistence"""
    try:
        os.makedirs("outputs", exist_ok=True)
        filepath = os.path.join("outputs", filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return filepath
    except Exception as e:
        print(f"Error saving to file: {str(e)}")
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            log_activity("Resume upload attempt", "User initiated resume processing")
            
            # Validate resume file
            if 'resume' not in request.files:
                flash('Please select a resume file', 'error')
                return render_template("index.html")
            
            resume_file = request.files['resume']
            if resume_file.filename == '':
                flash('Please select a resume file', 'error')
                return render_template("index.html")
            
            if not allowed_file(resume_file.filename):
                flash('Invalid file type. Please upload TXT, PDF, DOC, or DOCX files only.', 'error')
                return render_template("index.html")
            
            # Validate job description
            jd_text = request.form.get('job_description', '').strip()
            if not jd_text:
                flash('Please enter a job description', 'error')
                return render_template("index.html")
            
            # Get interview preferences
            interview_style = request.form.get('interview_style', 'balanced')
            difficulty_level = request.form.get('difficulty_level', 'medium')
            num_questions = int(request.form.get('num_questions', 8))

            print(f"Processing resume: {resume_file.filename}")
            print(f"Job description length: {len(jd_text)} characters")
            print(f"Interview preferences: {interview_style}, {difficulty_level}, {num_questions} questions")

            # Parse resume and job description
            log_activity("Parsing started", f"Resume: {resume_file.filename}")
            parsed_resume = parse_resume(resume_file)
            parsed_jd = parse_jd(jd_text)

            # Check for parsing errors
            if "error" in parsed_resume:
                flash(f'Error parsing resume: {parsed_resume["error"]}', 'error')
                log_activity("Parsing failed", f"Resume error: {parsed_resume['error']}")
                return render_template("index.html")
            
            if "error" in parsed_jd:
                flash(f'Error parsing job description: {parsed_jd["error"]}', 'error')
                log_activity("Parsing failed", f"JD error: {parsed_jd['error']}")
                return render_template("index.html")

            log_activity("Parsing completed", "Both resume and JD parsed successfully")
            
            # Save uploaded file
            filename = resume_file.filename
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            resume_file.seek(0)
            resume_file.save(file_path)

            # Advanced matching and analysis
            log_activity("Analysis started", "Generating comprehensive match analysis")
            matches = match_resume_jd(parsed_resume, parsed_jd)
            
            # Generate enhanced content
            improved_resume = generate_resume(parsed_resume, parsed_jd, resume_file.filename)
            cover_letter = generate_cover_letter(parsed_resume, parsed_jd)
            
            # Generate improvement plans
            improvement_plan = generate_skills_improvement_plan(parsed_resume, parsed_jd, matches)
            linkedin_tips = generate_linkedin_optimization(parsed_resume, parsed_jd)
            
            # Generate interview questions based on preferences
            questions = generate_questions(parsed_resume, parsed_jd, difficulty_level, num_questions)
            
            # Initialize interview simulator
            simulator = InterviewSimulator(parsed_resume, parsed_jd)
            greeting = simulator.start_interview(interview_style, difficulty_level)

            # Store data in session store (not Flask session)
            save_session_data("resume", parsed_resume)
            save_session_data("jd", parsed_jd)
            save_session_data("matches", matches)
            save_session_data("questions", questions)
            save_session_data("answers", [])
            save_session_data("feedback_history", [])
            save_session_data("q_num", 0)
            save_session_data("original_filename", resume_file.filename)
            save_session_data("interview_style", interview_style)
            save_session_data("difficulty_level", difficulty_level)
            save_session_data("simulator_greeting", greeting)
            save_session_data("improvement_plan", improvement_plan)
            save_session_data("linkedin_tips", linkedin_tips)
            
            # Store only minimal data in Flask session
            session['has_processed'] = True
            session['match_score'] = matches.get('overall_match_score', 0)

            log_activity("Analysis completed", f"Match score: {matches.get('overall_match_score', 'N/A')}")
            
            # Save data to files for backup
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            session_backup = {
                "timestamp": timestamp,
                "matches": matches,
                "questions": questions,
                "improvement_plan": improvement_plan,
                "linkedin_tips": linkedin_tips
            }
            save_to_file(session_backup, f"session_backup_{timestamp}.json")
            
            return render_template("results.html", 
                                 matches=matches,
                                 resume=improved_resume, 
                                 cover_letter=cover_letter,
                                 questions=questions,
                                 improvement_plan=improvement_plan,
                                 linkedin_tips=linkedin_tips,
                                 greeting=greeting,
                                 session_active=True)
        
        except Exception as e:
            error_msg = f'An error occurred: {str(e)}'
            flash(error_msg, 'error')
            log_activity("Processing error", str(e))
            print(f"Error in index route: {traceback.format_exc()}")
            return render_template("index.html")
    
    return render_template("index.html")

@app.route("/interview", methods=["GET", "POST"])
def interview():
    try:
        # Check if session has processed data
        has_processed = session.get("has_processed", False)
        if not has_processed:
            flash('Please process a resume and job description first.', 'error')
            return redirect('/')
        
        # Get data from session store
        q_num = get_session_data("q_num", 0)
        questions = get_session_data("questions", [])
        answers = get_session_data("answers", [])
        feedback_history = get_session_data("feedback_history", [])

        if not questions:
            flash('No questions available. Please process a resume and job description first.', 'error')
            return redirect('/')

        if request.method == "POST":
            answer = request.form.get("answer", "").strip()
            if not answer:
                flash('Please provide an answer', 'error')
                current_question = questions[q_num] if q_num < len(questions) else "No question available"
                progress_percent = int((q_num/len(questions))*100)
                
                return render_template("interview.html", 
                                     question=current_question, 
                                     q_num=q_num, 
                                     total=len(questions),
                                     feedback_history=feedback_history,
                                     progress_percent=progress_percent)
            
            # Save answer and generate feedback
            answers.append(answer)
            save_session_data("answers", answers)
            
            current_question = questions[q_num] if q_num < len(questions) else "Interview question"
            
            # Generate comprehensive feedback
            log_activity("Generating feedback", f"Question {q_num + 1}")
            feedback = provide_feedback(answer, current_question)
            
            # Store feedback in session store
            feedback_history.append({
                "q_num": q_num,
                "question": current_question,
                "answer": answer,
                "feedback": feedback[:500] + "..." if len(feedback) > 500 else feedback,
                "timestamp": datetime.now().isoformat()
            })
            save_session_data("feedback_history", feedback_history)
            
            q_num += 1
            save_session_data("q_num", q_num)

            # Check if interview is complete
            if q_num >= len(questions):
                # Generate comprehensive assessment
                log_activity("Interview completed", f"Total questions: {len(questions)}")
                comprehensive_feedback = provide_progressive_feedback(answers, questions, True)
                communication_analysis = analyze_communication_patterns(answers)
                
                # Save complete interview session to file
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                interview_complete_data = {
                    "questions": questions,
                    "answers": answers,
                    "feedback_history": feedback_history,
                    "comprehensive_feedback": comprehensive_feedback,
                    "communication_analysis": communication_analysis,
                    "timestamp": timestamp,
                    "match_score": session.get('match_score', 0)
                }
                
                save_to_file(interview_complete_data, f"interview_complete_{timestamp}.json")
                
                return render_template("interview.html", 
                                     done=True, 
                                     feedback=feedback,
                                     comprehensive_feedback=comprehensive_feedback,
                                     communication_analysis=communication_analysis,
                                     total_questions=len(questions),
                                     session_active=True)
            
            # Continue to next question
            progress_percent = int((q_num/len(questions))*100)
            
            return render_template("interview.html", 
                                 question=questions[q_num], 
                                 q_num=q_num, 
                                 total=len(questions),
                                 feedback=feedback,
                                 feedback_history=feedback_history,
                                 progress_percent=progress_percent,
                                 session_active=True)
        else:
            # GET request - start or restart interview
            save_session_data("q_num", 0)
            save_session_data("answers", [])
            save_session_data("feedback_history", [])
            
            if questions:
                return render_template("interview.html", 
                                     question=questions[0], 
                                     q_num=0, 
                                     total=len(questions),
                                     greeting="Welcome to your personalized interview simulation!",
                                     progress_percent=0,
                                     session_active=True)
            else:
                flash('No questions available for interview.', 'error')
                return redirect('/')
    
    except Exception as e:
        flash(f'An error occurred during interview: {str(e)}', 'error')
        log_activity("Interview error", str(e))
        print(f"Error in interview route: {traceback.format_exc()}")
        return redirect('/')

@app.route("/download/<doc_type>")
def download(doc_type):
    try:
        log_activity("Download requested", doc_type)
        
        if doc_type == "resume":
            original_filename = get_session_data("original_filename")
            if original_filename:
                name, ext = os.path.splitext(original_filename)
                enhanced_filename_pdf = f"{name}_enhanced.pdf"
                enhanced_path_pdf = os.path.join(app.config['UPLOAD_FOLDER'], enhanced_filename_pdf)
                
                if os.path.exists(enhanced_path_pdf):
                    return send_file(enhanced_path_pdf, as_attachment=True, download_name=enhanced_filename_pdf)
                
                enhanced_filename_txt = f"{name}_enhanced.txt"
                enhanced_path_txt = os.path.join(app.config['UPLOAD_FOLDER'], enhanced_filename_txt)
                
                if os.path.exists(enhanced_path_txt):
                    return send_file(enhanced_path_txt, as_attachment=True, download_name=enhanced_filename_txt)
            
            fallback_path = os.path.join("outputs", "resume.txt")
            if os.path.exists(fallback_path):
                return send_file(fallback_path, as_attachment=True, download_name="enhanced_resume.txt")
                
        elif doc_type == "cover_letter":
            cover_letter_path = os.path.join("outputs", "cover_letter.txt")
            if os.path.exists(cover_letter_path):
                return send_file(cover_letter_path, as_attachment=True, download_name="cover_letter.txt")
        
        elif doc_type == "improvement_plan":
            plan_files = [f for f in os.listdir("outputs") if f.startswith("improvement_plan_")]
            if plan_files:
                latest_file = max(plan_files, key=lambda x: os.path.getctime(os.path.join("outputs", x)))
                return send_file(os.path.join("outputs", latest_file), as_attachment=True, download_name="improvement_plan.txt")
        
        elif doc_type == "interview_assessment":
            assessment_files = [f for f in os.listdir("outputs") if f.startswith("interview_complete_")]
            if assessment_files:
                latest_file = max(assessment_files, key=lambda x: os.path.getctime(os.path.join("outputs", x)))
                return send_file(os.path.join("outputs", latest_file), as_attachment=True, download_name="interview_assessment.json")
        
        flash(f'{doc_type.replace("_", " ").title()} file not found', 'error')
        return redirect('/')
        
    except Exception as e:
        flash(f'Error downloading file: {str(e)}', 'error')
        log_activity("Download error", str(e))
        return redirect('/')

@app.route("/api/match-score")
def api_match_score():
    """API endpoint for getting match score"""
    try:
        matches = get_session_data("matches", {})
        return jsonify({
            "overall_match_score": matches.get("overall_match_score", 0),
            "matched_skills_count": len(matches.get("matched_skills", [])),
            "missing_skills_count": len(matches.get("missing_skills", [])),
            "recommendations_count": len(matches.get("recommendations", []))
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/skills-analysis")
def api_skills_analysis():
    """API endpoint for detailed skills analysis"""
    try:
        matches = get_session_data("matches", {})
        return jsonify({
            "matched_skills": matches.get("matched_skills", []),
            "missing_skills": matches.get("missing_skills", []),
            "strengths": matches.get("strengths", []),
            "improvement_areas": matches.get("improvement_areas", [])
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/interview-progress")
def api_interview_progress():
    """API endpoint for interview progress"""
    try:
        q_num = get_session_data("q_num", 0)
        questions = get_session_data("questions", [])
        total_questions = len(questions)
        progress = int((q_num / total_questions * 100)) if total_questions > 0 else 0
        
        return jsonify({
            "current_question": q_num,
            "total_questions": total_questions,
            "progress_percent": progress,
            "is_complete": q_num >= total_questions
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/generate-domain-questions", methods=["POST"])
def generate_domain_questions():
    """Generate domain-specific questions via AJAX"""
    try:
        data = request.json
        domain = data.get('domain', 'general')
        experience_level = data.get('experience_level', 'intermediate')
        num_questions = data.get('num_questions', 5)
        
        questions = generate_domain_specific_questions(domain, experience_level, num_questions)
        
        return jsonify({
            "success": True,
            "questions": questions,
            "domain": domain,
            "experience_level": experience_level
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/reset-session", methods=["POST"])
def reset_session():
    """Reset the current session"""
    try:
        clear_session_data()
        return jsonify({"success": True, "message": "Session reset successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/save-interview-session", methods=["POST"])
def save_interview_session():
    """Save current interview session to file"""
    try:
        answers = get_session_data("answers", [])
        questions = get_session_data("questions", [])
        feedback_history = get_session_data("feedback_history", [])
        
        if not answers:
            return jsonify({"success": False, "error": "No interview data to save"}), 400
        
        session_data = {
            "timestamp": datetime.now().isoformat(),
            "questions": questions,
            "answers": answers,
            "feedback_history": feedback_history,
            "match_score": session.get('match_score', 0)
        }
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"interview_session_{timestamp}.json"
        filepath = save_to_file(session_data, filename)
        
        if filepath:
            log_activity("Interview session saved", filename)
            return jsonify({"success": True, "filename": filename})
        else:
            return jsonify({"success": False, "error": "Failed to save session"}), 500
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/health")
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "message": "Enhanced Resume Matcher API is running",
        "timestamp": datetime.now().isoformat(),
        "version": "2.1",
        "session_store_size": len(session_store),
        "features": [
            "Advanced Resume Parsing",
            "AI-Powered Matching",
            "Adaptive Interview Simulation", 
            "Comprehensive Feedback",
            "Skills Analysis",
            "Career Guidance",
            "Optimized Session Management"
        ]
    })

@app.route("/stats")
def app_stats():
    """Application statistics"""
    try:
        # Count files in directories
        output_files = 0
        upload_files = 0
        
        if os.path.exists("outputs"):
            output_files = len([f for f in os.listdir("outputs") if os.path.isfile(os.path.join("outputs", f))])
        
        if os.path.exists("uploads"):
            upload_files = len([f for f in os.listdir("uploads") if os.path.isfile(os.path.join("uploads", f))])
        
        return jsonify({
            "total_outputs_generated": output_files,
            "total_files_processed": upload_files,
            "session_active": session.get("has_processed", False),
            "active_sessions": len(session_store),
            "current_session_questions": len(get_session_data("questions", [])),
            "current_session_progress": get_session_data("q_num", 0),
            "match_score": session.get('match_score', 0)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/about")
def about():
    """About page with application information"""
    return render_template("about.html")

@app.route("/help")
def help_page():
    """Help and documentation page"""
    return render_template("help.html")

@app.errorhandler(413)
def too_large(e):
    flash('File too large. Please upload a file smaller than 16MB.', 'error')
    log_activity("File too large", "User attempted to upload large file")
    return redirect('/')

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_error(e):
    flash('An internal error occurred. Please try again.', 'error')
    log_activity("Server error", str(e))
    return redirect('/')

@app.before_request
def log_requests():
    """Log all incoming requests for monitoring"""
    if request.endpoint not in ['static', 'health_check']:
        log_activity("Request", f"{request.method} {request.endpoint}")

@app.after_request
def after_request(response):
    """Add security headers and log responses"""
    # Add security headers
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    return response

if __name__ == "__main__":
    # Create necessary directories
    directories = ["outputs", "uploads", "templates", "static", "static/css", "static/js"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    # Create agents directory if it doesn't exist
    os.makedirs("agents", exist_ok=True)
    
    # Create __init__.py for agents package
    init_file = "agents/__init__.py"
    if not os.path.exists(init_file):
        with open(init_file, 'w') as f:
            f.write("# AI Agents Package\n")
    
    print("=" * 60)
    print("🚀 ENHANCED RESUME MATCHER APPLICATION v2.1")
    print("=" * 60)
    print("✨ NEW: Optimized Session Management!")
    print("   • Fixed cookie size limit issues")
    print("   • Server-side data storage")
    print("   • Improved interview persistence")
    print("   • Automatic data backup to files")
    print("=" * 60)
    print("✨ Features:")
    print("   • Advanced AI-powered resume parsing")
    print("   • Comprehensive job matching with scoring")
    print("   • Adaptive interview simulation")
    print("   • Personalized feedback and coaching")
    print("   • Skills gap analysis and improvement plans")
    print("   • LinkedIn optimization suggestions")
    print("   • Multi-format file support (PDF, DOC, TXT)")
    print("   • Real-time progress tracking")
    print("   • Session management and data persistence")
    print("   • RESTful API endpoints")
    print("=" * 60)
    print("📦 Dependencies needed:")
    print("   pip install flask python-dotenv google-generativeai")
    print("   pip install PyPDF2 python-docx (optional for file support)")
    print("=" * 60)
    print("🌐 Application URLs:")
    print("   Main App: http://localhost:5000")
    print("   Health Check: http://localhost:5000/health")
    print("   API Stats: http://localhost:5000/stats")
    print("   Help: http://localhost:5000/help")
    print("=" * 60)
    print("🔧 API Endpoints:")
    print("   GET  /api/match-score")
    print("   GET  /api/skills-analysis")
    print("   GET  /api/interview-progress")
    print("   POST /generate-domain-questions")
    print("   POST /reset-session")
    print("   POST /save-interview-session")
    print("=" * 60)
    print("🔧 Session Management:")
    print("   • Server-side storage (no cookie size limits)")
    print("   • Automatic file backups in outputs/")
    print("   • Interview progress persistence")
    print("=" * 60)
    
    log_activity("Application started", "Enhanced Resume Matcher v2.1 - Optimized Session Management")
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n🛑 Application stopped by user")
        log_activity("Application stopped", "User interrupted")
    except Exception as e:
        print(f"\n❌ Application error: {str(e)}")
        log_activity("Application error", str(e))