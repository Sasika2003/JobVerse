import json
import random
from datetime import datetime
from gemini_client import gemini_client

class InterviewSimulator:
    """
    Advanced interview simulator with adaptive questioning and realistic interview flow
    """
    
    def __init__(self, resume_data, jd_data):
        self.resume_data = resume_data
        self.jd_data = jd_data
        self.conversation_history = []
        self.performance_metrics = {
            "technical_score": 0,
            "communication_score": 0,
            "confidence_score": 0,
            "relevance_score": 0
        }
        self.interview_style = "balanced"  # balanced, technical-heavy, behavioral-heavy
        
    def start_interview(self, style="balanced", difficulty="medium"):
        """Initialize interview with specific style and difficulty"""
        self.interview_style = style
        self.difficulty = difficulty
        
        greeting = self._generate_interview_greeting()
        return greeting
    
    def next_question(self, previous_answer=None, question_number=0):
        """
        Generate next question based on interview flow and previous responses
        """
        try:
            # Update conversation history
            if previous_answer:
                self.conversation_history.append({
                    "question_number": question_number - 1,
                    "answer": previous_answer,
                    "timestamp": datetime.now().isoformat()
                })
            
            # Determine question type based on interview progression
            question_type = self._determine_next_question_type(question_number)
            
            # Generate contextually appropriate question
            if question_number == 0:
                # Opening question
                question = self._generate_opening_question()
            elif question_number < 3:
                # Early questions - general background
                question = self._generate_background_question(previous_answer)
            elif question_number < 6:
                # Technical/skill-based questions
                question = self._generate_technical_question(previous_answer)
            else:
                # Behavioral/cultural fit questions
                question = self._generate_behavioral_question(previous_answer)
            
            return question
            
        except Exception as e:
            print(f"Error generating next question: {str(e)}")
            return self._get_fallback_question(question_number)
    
    def _generate_interview_greeting(self):
        """Generate a realistic interview opening"""
        company_name = self.jd_data.get('company', 'our company')
        position = self.jd_data.get('position', 'this position')
        
        greetings = [
            f"Hello! Thank you for your interest in the {position} role at {company_name}. I'm excited to learn more about your background and experience today.",
            f"Welcome to the interview! I'm looking forward to our conversation about the {position} opportunity. Shall we get started?",
            f"Hi there! Thanks for taking the time to interview with us today for the {position} role. Let's dive into learning more about you."
        ]
        
        return random.choice(greetings)
    
    def _determine_next_question_type(self, question_number):
        """Determine the type of question based on interview progression"""
        if self.interview_style == "technical-heavy":
            if question_number < 2:
                return "background"
            elif question_number < 7:
                return "technical"
            else:
                return "behavioral"
        elif self.interview_style == "behavioral-heavy":
            if question_number < 2:
                return "background"
            elif question_number < 3:
                return "technical"
            else:
                return "behavioral"
        else:  # balanced
            if question_number < 2:
                return "background"
            elif question_number % 2 == 0:
                return "technical"
            else:
                return "behavioral"
    
    def _generate_opening_question(self):
        """Generate an engaging opening question"""
        try:
            prompt = f"""
Generate a natural, engaging opening interview question for a {self.jd_data.get('position', 'software engineer')} position.

The question should:
- Be welcoming and professional
- Allow the candidate to introduce themselves naturally
- Set a positive tone for the interview
- Be open-ended but focused

Provide only the question text:
"""
            
            opening_question = gemini_client.generate_text(prompt, max_tokens=150)
            return opening_question.strip()
            
        except Exception as e:
            return "Could you start by telling me a bit about yourself and what interests you about this role?"
    
    def _generate_background_question(self, previous_answer=None):
        """Generate background/experience questions"""
        try:
            context = f"Previous answer: {previous_answer}" if previous_answer else ""
            
            prompt = f"""
Generate a natural follow-up question about the candidate's background and experience.

CONTEXT:
Position: {self.jd_data.get('position', '')}
Required skills: {self.jd_data.get('skills', [])}
{context}

The question should:
- Flow naturally from previous conversation
- Explore relevant experience
- Be specific but not overly technical yet
- Help understand their background better

Provide only the question:
"""
            
            background_question = gemini_client.generate_text(prompt, max_tokens=200)
            return background_question.strip()
            
        except Exception as e:
            background_questions = [
                "What drew you to this field initially?",
                "Can you walk me through your most recent role and responsibilities?",
                "What has been your favorite project to work on so far?"
            ]
            return random.choice(background_questions)
    
    def _generate_technical_question(self, previous_answer=None):
        """Generate technical questions based on job requirements"""
        try:
            skills = self.jd_data.get('skills', [])
            resume_skills = self.resume_data.get('skills', [])
            context = f"Previous answer: {previous_answer[:200]}..." if previous_answer else ""
            
            prompt = f"""
Generate a technical interview question based on the job requirements.

JOB REQUIREMENTS:
Position: {self.jd_data.get('position', '')}
Required Skills: {skills}
Candidate Skills: {resume_skills}

{context}

Create a question that:
- Tests practical knowledge of relevant technologies
- Is appropriate for the role level
- Can be answered with specific examples
- Reveals problem-solving ability
- Is neither too basic nor impossibly difficult

Focus on skills that appear in both job requirements and candidate background.
Provide only the question:
"""
            
            technical_question = gemini_client.generate_text(prompt, max_tokens=250)
            return technical_question.strip()
            
        except Exception as e:
            # Fallback technical questions
            if skills:
                return f"Can you describe your experience with {random.choice(skills)} and how you've used it in recent projects?"
            else:
                return "What's a technical challenge you've faced recently and how did you solve it?"
    
    def _generate_behavioral_question(self, previous_answer=None):
        """Generate behavioral questions"""
        try:
            responsibilities = self.jd_data.get('responsibilities', [])
            context = f"Based on their previous answer: {previous_answer[:200]}..." if previous_answer else ""
            
            prompt = f"""
Generate a behavioral interview question relevant to the role.

ROLE CONTEXT:
Position: {self.jd_data.get('position', '')}
Key Responsibilities: {responsibilities}
{context}

Create a behavioral question that:
- Uses STAR method framework
- Is relevant to the role responsibilities
- Explores soft skills and cultural fit
- Allows for specific examples
- Reveals character and work style

Provide only the question:
"""
            
            behavioral_question = gemini_client.generate_text(prompt, max_tokens=200)
            return behavioral_question.strip()
            
        except Exception as e:
            behavioral_questions = [
                "Tell me about a time when you had to work with a difficult team member.",
                "Describe a situation where you had to learn something new quickly.",
                "Can you give me an example of a project where you took initiative?",
                "Tell me about a time when you had to handle multiple priorities."
            ]
            return random.choice(behavioral_questions)
    
    def evaluate_answer_real_time(self, answer, question):
        """Provide real-time evaluation of the answer"""
        try:
            prompt = f"""
You are an AI interview assistant. Quickly evaluate this answer and provide brief, encouraging feedback.

QUESTION: {question}
ANSWER: {answer}

Provide a brief assessment (2-3 sentences) that:
- Acknowledges what they did well
- Suggests one area for improvement if needed
- Maintains encouraging tone
- Is professional and helpful

Keep it concise and supportive:
"""
            
            evaluation = gemini_client.generate_text(prompt, max_tokens=300)
            
            # Update performance metrics
            self._update_performance_metrics(answer, question)
            
            return evaluation.strip()
            
        except Exception as e:
            return "Thank you for that response. I can see you've put thought into your answer."
    
    def _update_performance_metrics(self, answer, question):
        """Update performance tracking metrics"""
        try:
            answer_length = len(answer.split())
            
            # Basic scoring based on answer characteristics
            if answer_length > 50:
                self.performance_metrics["communication_score"] += 1
            
            # Look for technical terms
            technical_terms = set(['api', 'database', 'algorithm', 'framework', 'system', 'design', 'code', 'develop'])
            if any(term in answer.lower() for term in technical_terms):
                self.performance_metrics["technical_score"] += 1
                
            # Look for confidence indicators
            confidence_indicators = set(['successfully', 'achieved', 'improved', 'led', 'created', 'implemented'])
            if any(indicator in answer.lower() for indicator in confidence_indicators):
                self.performance_metrics["confidence_score"] += 1
                
        except Exception as e:
            print(f"Error updating metrics: {str(e)}")
    
    def _get_fallback_question(self, question_number):
        """Provide fallback questions when generation fails"""
        fallback_questions = [
            "Tell me about yourself and your background.",
            "What interests you most about this role?",
            "Can you describe a challenging project you've worked on?",
            "How do you handle working under pressure?",
            "What are your greatest professional strengths?",
            "Tell me about a time you had to learn something new quickly.",
            "How do you stay current with technology trends?",
            "What questions do you have for me about the role?"
        ]
        
        return fallback_questions[question_number % len(fallback_questions)]
    
    def get_interview_summary(self):
        """Generate final interview summary"""
        try:
            conversation_text = "\n".join([
                f"Q: {item.get('question', 'Question')}\nA: {item['answer']}" 
                for item in self.conversation_history
            ])
            
            prompt = f"""
Provide a brief interview summary based on this conversation:

{conversation_text}

PERFORMANCE METRICS:
Technical: {self.performance_metrics['technical_score']}
Communication: {self.performance_metrics['communication_score']}
Confidence: {self.performance_metrics['confidence_score']}

Create a professional summary that includes:
- Overall interview performance
- Key strengths demonstrated
- Areas for potential improvement
- General impression

Keep it balanced and constructive:
"""
            
            summary = gemini_client.generate_text(prompt, max_tokens=500)
            return summary.strip()
            
        except Exception as e:
            return f"Interview completed with {len(self.conversation_history)} questions answered. Thank you for participating!"

# Utility functions for backwards compatibility
def next_question(previous_answer=None, question_number=0, resume_data=None, jd_data=None):
    """
    Backwards compatible function for existing code
    """
    if resume_data and jd_data:
        simulator = InterviewSimulator(resume_data, jd_data)
        return simulator.next_question(previous_answer, question_number)
    else:
        # Fallback for missing data
        basic_questions = [
            "Tell me about your background.",
            "What interests you about this role?",
            "Describe a challenging project.",
            "How do you handle pressure?",
            "What are your strengths?"
        ]
        return basic_questions[question_number % len(basic_questions)]