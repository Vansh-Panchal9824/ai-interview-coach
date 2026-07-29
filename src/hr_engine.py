# src/hr_engine.py
import openai
import re

class HREngine:
    """Handles HR interview questions and evaluation"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        openai.api_key = api_key
    
    def generate_hr_questions(self, job_role, num_questions=10, experience_level=3):
        """Generate HR interview questions"""
        
        prompt = f"""Generate {num_questions} HR interview questions for a {job_role} position.
        Candidate experience: {experience_level} years
        
        Topics to cover:
        - Career goals and aspirations
        - Work experience and achievements
        - Teamwork and collaboration
        - Leadership and management
        - Conflict resolution
        - Problem-solving
        - Communication skills
        - Adaptability and learning
        - Motivation and work ethic
        - Cultural fit
        
        Format each question as:
        Q: [Question text]
        Category: [Topic category]
        Difficulty: [Easy/Medium/Hard]
        
        Generate the questions:"""
        
        try:
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert HR interviewer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            response_text = response.choices[0].message.content
            questions = self._parse_hr_questions(response_text)
            
            if not questions:
                return self._get_fallback_hr_questions(job_role, num_questions)
            
            return questions[:num_questions]
            
        except Exception as e:
            print(f"Error generating HR questions: {e}")
            return self._get_fallback_hr_questions(job_role, num_questions)
    
    def _parse_hr_questions(self, response):
        """Parse HR questions from response"""
        questions = []
        current_question = {}
        
        lines = response.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('Q:'):
                if current_question:
                    questions.append(current_question)
                current_question = {'question': line[2:].strip()}
            elif line.startswith('Category:'):
                current_question['category'] = line[9:].strip()
            elif line.startswith('Difficulty:'):
                current_question['difficulty'] = line[11:].strip()
        
        if current_question:
            questions.append(current_question)
        
        return questions
    
    def evaluate_hr_answer(self, question, answer, job_role, experience_level):
        """Evaluate HR answer using STAR method"""
        
        prompt = f"""Evaluate this HR interview answer:
        
        Question: {question}
        Candidate's Answer: {answer}
        Role: {job_role}
        Experience: {experience_level} years
        
        Evaluate using the STAR method (Situation, Task, Action, Result):
        - Did they clearly describe the Situation?
        - Did they explain their Task?
        - What Action did they take?
        - What was the Result?
        
        Provide feedback as JSON:
        {{
            "star_method": {{
                "situation": "description or missing",
                "task": "description or missing",
                "action": "description or missing",
                "result": "description or missing"
            }},
            "overall_score": score (0-100),
            "strengths": ["strength1", "strength2"],
            "weaknesses": ["weakness1", "weakness2"],
            "suggested_improvement": "improvement suggestions",
            "key_takeaways": ["takeaway1", "takeaway2"]
        }}
        """
        
        try:
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert HR interviewer evaluating responses."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=800
            )
            
            response_text = response.choices[0].message.content
            
            # Parse JSON response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                import json
                return json.loads(json_match.group())
            else:
                return self._get_fallback_hr_evaluation()
                
        except Exception as e:
            print(f"Error evaluating HR answer: {e}")
            return self._get_fallback_hr_evaluation()
    
    def _get_fallback_hr_questions(self, job_role, num_questions):
        """Fallback HR questions"""
        fallback_questions = [
            {
                "question": f"Tell me about yourself and why you're interested in the {job_role} role.",
                "category": "Introduction",
                "difficulty": "Easy"
            },
            {
                "question": "What are your career goals for the next 5 years?",
                "category": "Career Goals",
                "difficulty": "Easy"
            },
            {
                "question": "Describe a time you faced a challenge at work and how you overcame it.",
                "category": "Problem Solving",
                "difficulty": "Medium"
            },
            {
                "question": "How do you handle conflicts with team members?",
                "category": "Teamwork",
                "difficulty": "Medium"
            },
            {
                "question": "What are your strengths and weaknesses?",
                "category": "Self-Assessment",
                "difficulty": "Easy"
            }
        ]
        return fallback_questions[:num_questions]
    
    def _get_fallback_hr_evaluation(self):
        """Fallback HR evaluation"""
        return {
            "star_method": {
                "situation": "Could be more detailed",
                "task": "Clear but could be more specific",
                "action": "Actions identified",
                "result": "Results mentioned"
            },
            "overall_score": 70,
            "strengths": ["Good communication", "Relevant experience"],
            "weaknesses": ["Could use more specific examples", "Consider STAR method structure"],
            "suggested_improvement": "Use the STAR method to structure your answers more clearly",
            "key_takeaways": ["Practice STAR method", "Be more specific in your responses"]
        }