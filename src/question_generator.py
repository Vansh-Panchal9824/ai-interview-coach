# src/question_generator.py
import openai
import re

class QuestionGenerator:
    """Handles dynamic question generation based on job roles and skills"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        openai.api_key = api_key
        self.question_cache = {}
    
    def generate_questions(self, job_role, num_questions=5, experience_level=3,
                          skills=None, tech_stack=None, question_type="both",
                          difficulty="medium"):
        """Generate interview questions based on parameters"""
        
        # Create cache key
        cache_key = f"{job_role}_{num_questions}_{experience_level}_{question_type}_{difficulty}"
        
        # Check cache
        if cache_key in self.question_cache:
            return self.question_cache[cache_key]
        
        # If skills not provided, extract from role
        if skills is None:
            skills = self._get_skills_for_role(job_role)
        
        if tech_stack is None:
            tech_stack = self._get_tech_stack_for_role(job_role)
        
        # Create prompt
        prompt = f"""You are an expert interviewer for the role of {job_role}. 
Generate {num_questions} interview questions for a candidate with {experience_level} years of experience.

Required Skills: {', '.join(skills)}
Technology Stack: {', '.join(tech_stack)}

Question Type: {question_type}
Difficulty Level: {difficulty}

Rules:
1. Questions should be relevant to the role and skills
2. Questions should vary in difficulty
3. For technical questions, include practical scenarios
4. For HR questions, focus on behavioral and situational aspects
5. Ensure questions are clear and unambiguous

Format each question exactly as:
Q: [Question text]
Type: [Technical/HR]
Difficulty: [Easy/Medium/Hard]
Topic: [Relevant topic]

Generate the questions:"""
        
        # Generate questions using OpenAI
        try:
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert interviewer generating interview questions."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            response_text = response.choices[0].message.content
            
            # Parse questions
            questions = self._parse_questions(response_text)
            
            # Cache the questions
            self.question_cache[cache_key] = questions
            
            return questions
        except Exception as e:
            print(f"Error generating questions: {e}")
            # Return fallback questions
            return self._get_fallback_questions(job_role, num_questions)
    
    def _parse_questions(self, response):
        """Parse the LLM response into structured questions"""
        questions = []
        current_question = {}
        
        lines = response.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('Q:'):
                if current_question:
                    questions.append(current_question)
                current_question = {'question': line[2:].strip()}
            elif line.startswith('Type:'):
                current_question['type'] = line[5:].strip()
            elif line.startswith('Difficulty:'):
                current_question['difficulty'] = line[11:].strip()
            elif line.startswith('Topic:'):
                current_question['topic'] = line[6:].strip()
        
        if current_question:
            questions.append(current_question)
        
        if not questions:
            return self._get_fallback_questions("", 3)
        
        return questions
    
    def _get_fallback_questions(self, role, num_questions):
        """Provide fallback questions if API fails"""
        fallback_questions = [
            {
                "question": f"Tell me about your experience with {role} and why you're interested in this role.",
                "type": "HR",
                "difficulty": "Easy",
                "topic": "Introduction"
            },
            {
                "question": "Describe a challenging project you worked on and how you overcame the obstacles.",
                "type": "Technical",
                "difficulty": "Medium",
                "topic": "Problem Solving"
            },
            {
                "question": "How do you stay updated with the latest technologies and industry trends?",
                "type": "HR",
                "difficulty": "Easy",
                "topic": "Learning"
            },
            {
                "question": "Explain a technical concept you're most passionate about.",
                "type": "Technical",
                "difficulty": "Medium",
                "topic": "Technical Knowledge"
            },
            {
                "question": "How do you handle feedback and criticism?",
                "type": "HR",
                "difficulty": "Easy",
                "topic": "Soft Skills"
            }
        ]
        return fallback_questions[:min(num_questions, len(fallback_questions))]
    
    def _get_skills_for_role(self, role):
        """Get default skills for a given role"""
        skills_map = {
            "software engineer": ["Python", "Java", "Data Structures", "Algorithms", 
                                 "System Design", "Database", "API Design"],
            "data scientist": ["Python", "Statistics", "Machine Learning", 
                             "Data Analysis", "SQL", "Deep Learning"],
            "devops engineer": ["Docker", "Kubernetes", "CI/CD", "Cloud", 
                              "Linux", "Scripting"],
            "frontend developer": ["JavaScript", "React", "HTML/CSS", "Web APIs", 
                                 "Performance Optimization"],
            "backend developer": ["Java", "Spring Boot", "Microservices", 
                                "SQL", "API Design", "Caching"],
            "product manager": ["Product Strategy", "User Research", "Agile", 
                              "Data Analysis", "Communication"]
        }
        
        role_lower = role.lower()
        for key in skills_map:
            if key in role_lower:
                return skills_map[key]
        
        return ["Programming", "Problem Solving", "Communication"]
    
    def _get_tech_stack_for_role(self, role):
        """Get default tech stack for a given role"""
        tech_map = {
            "software engineer": ["Python", "Java", "SQL", "Git", "Docker"],
            "data scientist": ["Python", "Pandas", "Scikit-learn", "TensorFlow", "SQL"],
            "devops engineer": ["Docker", "Kubernetes", "AWS", "Jenkins", "Terraform"],
            "frontend developer": ["React", "TypeScript", "CSS", "Webpack", "Git"],
            "backend developer": ["Spring Boot", "PostgreSQL", "Redis", "Kafka", "Docker"],
            "product manager": ["Jira", "Confluence", "Miro", "Tableau"]
        }
        
        role_lower = role.lower()
        for key in tech_map:
            if key in role_lower:
                return tech_map[key]
        
        return ["Git", "CI/CD", "Cloud Services"]