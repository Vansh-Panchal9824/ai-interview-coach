# src/interview_engine.py
from src.question_generator import QuestionGenerator
from src.answer_evaluator import AnswerEvaluator
from src.conversation_manager import ConversationManager

class InterviewEngine:
    """Main interview engine that orchestrates the entire interview process"""
    
    def __init__(self, api_key, job_role, experience_level, skills):
        self.api_key = api_key
        self.job_role = job_role
        self.experience_level = experience_level
        self.skills = skills
        
        self.conversation_manager = ConversationManager(
            api_key=api_key,
            job_role=job_role,
            experience_level=experience_level,
            skills=skills
        )
        
        self.questions = []
        self.answers = []
        self.current_question_index = 0
        self.is_interview_active = False
    
    def start_interview(self, num_questions=5):
        """Start a new interview session"""
        self.is_interview_active = True
        return self.conversation_manager.start_interview(num_questions)
    
    def get_current_question(self):
        """Get the current question"""
        if not self.is_interview_active:
            return None
        return self.conversation_manager.get_current_question()
    
    def submit_answer(self, answer):
        """Submit an answer and get evaluation"""
        if not self.is_interview_active:
            return {"error": "Interview is not active"}
        
        result = self.conversation_manager.submit_answer(answer)
        
        if result.get('is_complete'):
            self.is_interview_active = False
            summary = self.conversation_manager.generate_interview_summary()
            result['summary'] = summary
        
        return result
    
    def generate_interview_summary(self):
        """Generate a summary of the interview"""
        return self.conversation_manager.generate_interview_summary()
    
    def end_interview(self):
        """End the current interview session"""
        self.is_interview_active = False
        return self.generate_interview_summary()