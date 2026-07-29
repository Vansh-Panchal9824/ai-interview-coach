# src/conversation_manager.py
from src.question_generator import QuestionGenerator
from src.answer_evaluator import AnswerEvaluator

class ConversationManager:
    """Manages multi-turn conversations during interviews"""
    
    def __init__(self, api_key, job_role, experience_level, skills):
        self.api_key = api_key
        self.job_role = job_role
        self.experience_level = experience_level
        self.skills = skills
        
        self.question_generator = QuestionGenerator(api_key)
        self.answer_evaluator = AnswerEvaluator(api_key)
        
        self.current_question_index = 0
        self.questions = []
        self.answers = []
        self.conversation_history = []
    
    def start_interview(self, num_questions=5):
        """Start a new interview session"""
        self.questions = self.question_generator.generate_questions(
            job_role=self.job_role,
            num_questions=num_questions,
            experience_level=self.experience_level,
            skills=self.skills
        )
        self.current_question_index = 0
        self.answers = []
        self.conversation_history = []
        
        return self.get_current_question()
    
    def get_current_question(self):
        """Get the current question"""
        if self.current_question_index < len(self.questions):
            question = self.questions[self.current_question_index]
            return {
                "question": question.get('question', ''),
                "type": question.get('type', 'Technical'),
                "difficulty": question.get('difficulty', 'Medium'),
                "topic": question.get('topic', 'General'),
                "index": self.current_question_index + 1,
                "total": len(self.questions)
            }
        return None
    
    def submit_answer(self, answer):
        """Submit an answer and get evaluation"""
        current_q = self.questions[self.current_question_index]
        question_text = current_q.get('question', '')
        
        # Evaluate the answer
        evaluation = self.answer_evaluator.evaluate_answer(
            question=question_text,
            answer=answer,
            skills=self.skills,
            job_role=self.job_role,
            experience_level=self.experience_level
        )
        
        # Store answer data
        answer_data = {
            "question": question_text,
            "answer": answer,
            "evaluation": evaluation,
            "question_type": current_q.get('type', 'Technical'),
            "difficulty": current_q.get('difficulty', 'Medium'),
            "topic": current_q.get('topic', 'General')
        }
        self.answers.append(answer_data)
        
        # Update conversation history
        self.conversation_history.append({
            "role": "interviewer",
            "content": question_text
        })
        self.conversation_history.append({
            "role": "candidate",
            "content": answer
        })
        
        # Move to next question
        self.current_question_index += 1
        is_complete = self.current_question_index >= len(self.questions)
        
        return {
            "evaluation": evaluation,
            "next_question": self.get_current_question() if not is_complete else None,
            "is_complete": is_complete
        }
    
    def generate_interview_summary(self):
        """Generate a summary of the interview"""
        if not self.answers:
            return {}
        
        evaluations = [a['evaluation'] for a in self.answers]
        summary = self.answer_evaluator.get_feedback_summary(evaluations)
        
        # Add additional interview metadata
        summary.update({
            "total_questions_answered": len(self.answers),
            "question_types": [a['question_type'] for a in self.answers],
            "difficulties": [a['difficulty'] for a in self.answers],
            "topics_covered": list(set([a['topic'] for a in self.answers if a.get('topic')])),
            "interview_complete": len(self.answers) == len(self.questions)
        })
        
        return summary
    
    def get_conversation_history(self):
        """Get the full conversation history"""
        return self.conversation_history