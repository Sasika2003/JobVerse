#!/usr/bin/env python3
"""
Quick test to verify the fixes work
"""

def test_generator_fallback():
    """Test the generator agent with fallback systems"""
    print("🔄 Testing generator agent fallback...")
    
    from agents.generator_agent import create_fallback_resume, create_fallback_cover_letter
    
    # Test data
    resume_data = {
        "skills": ["Python", "Machine Learning", "Data Science"],
        "experience": ["3 years", "Senior Developer"],
        "education": ["Bachelor's in Computer Science"]
    }
    
    jd_data = {
        "skills": ["Python", "Machine Learning", "JavaScript"],
        "requirements": ["3+ years experience", "Bachelor's degree"]
    }
    
    # Test fallback resume
    resume = create_fallback_resume(resume_data, jd_data)
    print(f"✅ Fallback resume generated: {len(resume)} characters")
    print(f"   Preview: {resume[:100]}...")
    
    # Test fallback cover letter
    cover_letter = create_fallback_cover_letter(resume_data, jd_data)
    print(f"✅ Fallback cover letter generated: {len(cover_letter)} characters")
    print(f"   Preview: {cover_letter[:100]}...")
    
    return True

def test_question_fallback():
    """Test the question agent with fallback systems"""
    print("\n🔄 Testing question agent fallback...")
    
    from agents.question_agent import generate_fallback_questions
    
    # Test data
    resume_data = {
        "skills": ["Python", "Machine Learning", "Data Science"],
        "experience": ["3 years", "Senior Developer"],
        "education": ["Bachelor's in Computer Science"]
    }
    
    jd_data = {
        "skills": ["Python", "Machine Learning", "JavaScript"],
        "requirements": ["3+ years experience", "Bachelor's degree"]
    }
    
    # Test fallback questions
    questions = generate_fallback_questions(resume_data, jd_data)
    print(f"✅ Fallback questions generated: {len(questions)} questions")
    for i, q in enumerate(questions, 1):
        print(f"   {i}. {q}")
    
    return True

def test_feedback_fallback():
    """Test the feedback agent with fallback systems"""
    print("\n🔄 Testing feedback agent fallback...")
    
    from agents.feedback_agent import generate_fallback_feedback
    
    # Test data
    answer = "I have experience with Python and machine learning. I worked on several projects involving data analysis."
    question = "Tell me about your experience with Python and machine learning."
    
    # Test fallback feedback
    feedback = generate_fallback_feedback(answer, question)
    print(f"✅ Fallback feedback generated: {len(feedback)} characters")
    print(f"   Preview: {feedback[:150]}...")
    
    return True

def main():
    """Run all tests"""
    print("🧪 Quick Test - Fallback Systems")
    print("=" * 40)
    
    tests = [
        test_generator_fallback,
        test_question_fallback,
        test_feedback_fallback
    ]
    
    passed = 0
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    print(f"\n📊 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All fallback systems working correctly!")
        print("The application will work even if AI models fail to load.")
    else:
        print("⚠️  Some tests failed. Check the error messages above.")
    
    return passed == len(tests)

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
