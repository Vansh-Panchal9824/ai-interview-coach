# src/mcq_engine.py
import openai
import random
import json
import re

class MCQEngine:
    """Handles MCQ (Multiple Choice Questions) tests for aptitude and role-specific questions"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        openai.api_key = api_key
        self.question_cache = {}
    
    def generate_mcq_test(self, job_role, num_questions=40, include_aptitude=True, 
                          include_technical=True, difficulty="medium"):
        """Generate a complete MCQ test with aptitude and technical questions"""
        
        cache_key = f"{job_role}_{num_questions}_{include_aptitude}_{include_technical}_{difficulty}"
        
        if cache_key in self.question_cache:
            return self.question_cache[cache_key]
        
        questions = []
        
        # Calculate split between aptitude and technical
        if include_aptitude and include_technical:
            aptitude_count = num_questions // 2
            technical_count = num_questions - aptitude_count
        elif include_aptitude:
            aptitude_count = num_questions
            technical_count = 0
        else:
            aptitude_count = 0
            technical_count = num_questions
        
        # Generate aptitude questions
        if aptitude_count > 0:
            aptitude_questions = self._generate_aptitude_questions(aptitude_count, difficulty)
            questions.extend(aptitude_questions)
        
        # Generate technical questions
        if technical_count > 0:
            technical_questions = self._generate_technical_questions(job_role, technical_count, difficulty)
            questions.extend(technical_questions)
        
        # Shuffle questions
        random.shuffle(questions)
        
        # Add question numbers
        for i, q in enumerate(questions, 1):
            q['id'] = i
        
        self.question_cache[cache_key] = questions
        return questions
    
    def _generate_aptitude_questions(self, count, difficulty):
        """Generate aptitude/math questions"""
        prompt = f"""Generate {count} aptitude and mathematical reasoning multiple choice questions.
        
        Difficulty Level: {difficulty}
        
        Topics to cover:
        - Quantitative Aptitude (percentages, ratios, averages, time-speed-distance)
        - Logical Reasoning
        - Data Interpretation
        - Number Series
        - Probability and Statistics
        
        For each question, provide:
        1. Question text
        2. 4 options (A, B, C, D)
        3. Correct answer
        4. Explanation
        
        Format each question as JSON:
        {{
            "type": "aptitude",
            "question": "question text",
            "options": ["A. option1", "B. option2", "C. option3", "D. option4"],
            "correct_answer": "A",
            "explanation": "explanation of the correct answer",
            "topic": "topic name",
            "difficulty": "{difficulty}"
        }}
        
        Generate the questions:"""
        
        try:
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert aptitude test generator."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            response_text = response.choices[0].message.content
            questions = self._parse_mcq_response(response_text)
            
            if not questions:
                return self._get_fallback_aptitude_questions(count)
            
            return questions[:count]
        except Exception as e:
            print(f"Error generating aptitude questions: {e}")
            return self._get_fallback_aptitude_questions(count)
    
    def _generate_technical_questions(self, job_role, count, difficulty):
        """Generate technical MCQ questions for the specific job role"""
        
        prompt = f"""Generate {count} technical multiple choice questions for a {job_role} position.
        
        Difficulty Level: {difficulty}
        
        Topics to cover based on the role:
        - Core concepts
        - Programming languages
        - Frameworks and tools
        - Best practices
        - Problem-solving scenarios
        
        For each question, provide:
        1. Question text
        2. 4 options (A, B, C, D)
        3. Correct answer
        4. Explanation
        
        Format each question as JSON:
        {{
            "type": "technical",
            "question": "question text",
            "options": ["A. option1", "B. option2", "C. option3", "D. option4"],
            "correct_answer": "A",
            "explanation": "explanation of the correct answer",
            "topic": "topic name",
            "difficulty": "{difficulty}"
        }}
        
        Generate the questions:"""
        
        try:
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": f"You are an expert technical interviewer for {job_role} roles."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            response_text = response.choices[0].message.content
            questions = self._parse_mcq_response(response_text)
            
            if not questions:
                return self._get_fallback_technical_questions(job_role, count)
            
            return questions[:count]
        except Exception as e:
            print(f"Error generating technical questions: {e}")
            return self._get_fallback_technical_questions(job_role, count)
    
    def _parse_mcq_response(self, response):
        """Parse MCQ response from OpenAI"""
        questions = []
        
        try:
            # Try to find JSON arrays in the response
            json_matches = re.findall(r'\{[^{}]*\}', response, re.DOTALL)
            
            for match in json_matches:
                try:
                    q = json.loads(match)
                    if 'question' in q and 'options' in q and 'correct_answer' in q:
                        questions.append(q)
                except:
                    continue
            
            # If no JSON found, try to parse from text
            if not questions:
                questions = self._parse_mcq_from_text(response)
            
        except Exception as e:
            print(f"Error parsing MCQ response: {e}")
        
        return questions
    
    def _parse_mcq_from_text(self, text):
        """Parse MCQ from text format if JSON parsing fails"""
        questions = []
        blocks = text.split('\n\n')
        
        for block in blocks:
            if not block.strip():
                continue
            
            lines = block.strip().split('\n')
            question_data = {}
            options = []
            
            for line in lines:
                line = line.strip()
                if line and not line.startswith(('A.', 'B.', 'C.', 'D.', 'Answer:', 'Explanation:')):
                    if 'question' not in question_data:
                        question_data['question'] = line
                elif line.startswith(('A.', 'B.', 'C.', 'D.')):
                    options.append(line)
                elif line.startswith('Answer:'):
                    question_data['correct_answer'] = line.replace('Answer:', '').strip()
                elif line.startswith('Explanation:'):
                    question_data['explanation'] = line.replace('Explanation:', '').strip()
            
            if 'question' in question_data and options and 'correct_answer' in question_data:
                question_data['options'] = options
                question_data['type'] = 'aptitude'
                question_data['topic'] = 'General'
                question_data['difficulty'] = 'medium'
                questions.append(question_data)
        
        return questions
    
    def _get_fallback_aptitude_questions(self, count):
        """Provide fallback aptitude questions"""
        fallback_questions = [
            {
                "type": "aptitude",
                "question": "If 60% of a number is 120, what is the number?",
                "options": ["A. 150", "B. 180", "C. 200", "D. 220"],
                "correct_answer": "C",
                "explanation": "60% = 120, so 100% = 120 * 100 / 60 = 200",
                "topic": "Percentage",
                "difficulty": "Easy"
            },
            {
                "type": "aptitude",
                "question": "What is the next number in the series: 2, 6, 12, 20, 30, ?",
                "options": ["A. 40", "B. 42", "C. 44", "D. 46"],
                "correct_answer": "B",
                "explanation": "The pattern is: +4, +6, +8, +10, so next is +12: 30 + 12 = 42",
                "topic": "Number Series",
                "difficulty": "Easy"
            },
            {
                "type": "aptitude",
                "question": "What is the probability of getting a sum of 7 when two dice are rolled?",
                "options": ["A. 1/12", "B. 1/6", "C. 1/4", "D. 1/3"],
                "correct_answer": "B",
                "explanation": "There are 6 combinations that sum to 7 out of 36 total combinations. 6/36 = 1/6",
                "topic": "Probability",
                "difficulty": "Medium"
            }
        ]
        return fallback_questions[:min(count, len(fallback_questions))]
    
    def _get_fallback_technical_questions(self, job_role, count):
        """Provide fallback technical questions"""
        fallback_questions = [
            {
                "type": "technical",
                "question": f"What is the most important skill for a {job_role}?",
                "options": ["A. Problem Solving", "B. Communication", "C. Technical Knowledge", "D. All of the above"],
                "correct_answer": "D",
                "explanation": f"All skills are important for a successful {job_role}",
                "topic": "General",
                "difficulty": "Easy"
            },
            {
                "type": "technical",
                "question": "What is the time complexity of binary search?",
                "options": ["A. O(1)", "B. O(log n)", "C. O(n)", "D. O(n log n)"],
                "correct_answer": "B",
                "explanation": "Binary search has O(log n) time complexity as it divides the search space in half each time.",
                "topic": "Algorithms",
                "difficulty": "Easy"
            }
        ]
        return fallback_questions[:min(count, len(fallback_questions))]
    
    def evaluate_mcq_answers(self, questions, user_answers):
        """Evaluate MCQ answers and provide score"""
        results = []
        correct_count = 0
        
        for i, question in enumerate(questions):
            user_answer = user_answers.get(str(i), '')
            correct_answer = question.get('correct_answer', '').strip()
            
            is_correct = user_answer.upper() == correct_answer.upper() if correct_answer else False
            
            if is_correct:
                correct_count += 1
            
            results.append({
                'question_id': i,
                'question': question.get('question', ''),
                'user_answer': user_answer,
                'correct_answer': correct_answer,
                'is_correct': is_correct,
                'explanation': question.get('explanation', '')
            })
        
        total = len(questions)
        score_percentage = (correct_count / total) * 100 if total > 0 else 0
        
        return {
            'results': results,
            'total': total,
            'correct': correct_count,
            'wrong': total - correct_count,
            'score_percentage': round(score_percentage, 2),
            'feedback': self._get_feedback(score_percentage)
        }
    
    def _get_feedback(self, score):
        """Get feedback based on score"""
        if score >= 90:
            return "Excellent! You have a strong understanding of the subject."
        elif score >= 75:
            return "Good job! You have a solid understanding with room for improvement."
        elif score >= 60:
            return "Fair performance. Review the topics you missed and practice more."
        else:
            return "Needs improvement. Focus on understanding core concepts and practice regularly."