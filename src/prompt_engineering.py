# src/prompt_engineering.py
from langchain.prompts import PromptTemplate
from typing import Dict, List

class PromptEngineering:
    """Class to handle prompt engineering for different interview scenarios"""
    
    @staticmethod
    def get_question_generation_prompt():
        """Prompt template for generating interview questions"""
        template = """
        You are an expert interviewer for the role of {job_role}. 
        Generate {num_questions} interview questions for a candidate with {experience_level} years of experience.
        
        Required Skills: {skills}
        Technology Stack: {tech_stack}
        
        Question Type: {question_type} (Technical/HR)
        Difficulty Level: {difficulty}
        
        Rules:
        1. Questions should be relevant to the role and skills
        2. Questions should vary in difficulty
        3. For technical questions, include practical scenarios
        4. For HR questions, focus on behavioral and situational aspects
        5. Ensure questions are clear and unambiguous
        
        Format each question as:
        Q: [Question text]
        Type: [Technical/HR]
        Difficulty: [Easy/Medium/Hard]
        Topic: [Relevant topic]
        
        Generate the questions:
        """
        
        return PromptTemplate(
            input_variables=["job_role", "num_questions", "experience_level", 
                           "skills", "tech_stack", "question_type", "difficulty"],
            template=template
        )
    
    @staticmethod
    def get_answer_evaluation_prompt():
        """Prompt template for evaluating answers"""
        template = """
        You are an expert interviewer evaluating a candidate's response.
        
        Question: {question}
        Candidate's Answer: {answer}
        Expected Skills: {skills}
        Role: {job_role}
        Experience Level: {experience_level}
        
        Please evaluate the response on the following criteria:
        1. Technical Accuracy (0-10): Is the information technically correct?
        2. Clarity (0-10): Is the response clear and well-structured?
        3. Communication (0-10): How effective is the communication?
        4. Completeness (0-10): Does it fully address the question?
        5. Relevance (0-10): Is the answer relevant to the role?
        
        Provide:
        - Scores for each criterion
        - Overall score (0-100)
        - Strengths: What was done well?
        - Weaknesses: What could be improved?
        - Suggested Improvement: How can the answer be improved?
        - Key Takeaways: Important points to remember
        
        Format the response as JSON:
        {
            "technical_accuracy": score,
            "clarity": score,
            "communication": score,
            "completeness": score,
            "relevance": score,
            "overall_score": score,
            "strengths": ["strength1", "strength2"],
            "weaknesses": ["weakness1", "weakness2"],
            "suggested_improvement": "improvement text",
            "key_takeaways": ["takeaway1", "takeaway2"]
        }
        """
        
        return PromptTemplate(
            input_variables=["question", "answer", "skills", "job_role", "experience_level"],
            template=template
        )
    
    @staticmethod
    def get_context_aware_prompt():
        """Prompt for generating context-aware follow-up questions"""
        template = """
        Based on the previous conversation, generate a relevant follow-up question.
        
        Previous Question: {previous_question}
        Candidate's Answer: {candidate_answer}
        Candidate's Score: {score}
        Role: {job_role}
        
        Generate a follow-up question that:
        1. Explores deeper into the topic
        2. Addresses any gaps in the previous answer
        3. Provides an opportunity for the candidate to improve
        4. Is conversational and natural
        
        Follow-up Question:
        """
        
        return PromptTemplate(
            input_variables=["previous_question", "candidate_answer", "score", "job_role"],
            template=template
        )
    
    @staticmethod
    def get_personalized_recommendation_prompt():
        """Prompt for generating personalized recommendations"""
        template = """
        Based on the interview performance, provide personalized recommendations.
        
        Interview Summary:
        - Role: {job_role}
        - Experience: {experience_level}
        - Overall Score: {overall_score}
        - Strengths: {strengths}
        - Areas for Improvement: {weaknesses}
        - Skills Tested: {skills_tested}
        
        Provide recommendations for:
        1. Technical Skills: Which areas to focus on
        2. Communication: How to improve delivery
        3. Interview Strategy: Tips for better performance
        4. Study Resources: Specific topics to study
        5. Practice Areas: What to practice more
        
        Format as a comprehensive, actionable plan.
        """
        
        return PromptTemplate(
            input_variables=["job_role", "experience_level", "overall_score", 
                           "strengths", "weaknesses", "skills_tested"],
            template=template
        )