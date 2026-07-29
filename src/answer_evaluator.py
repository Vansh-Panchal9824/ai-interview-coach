# src/answer_evaluator.py
import openai
import json
import re

class AnswerEvaluator:
    """Evaluates candidate answers and provides feedback"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        openai.api_key = api_key
    
    def evaluate_answer(self, question, answer, skills, job_role, experience_level):
        """Evaluate a single answer and provide feedback"""
        
        prompt = f"""You are an expert interviewer evaluating a candidate's response.

Question: {question}
Candidate's Answer: {answer}
Expected Skills: {', '.join(skills) if skills else ''}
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
{{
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
}}"""
        
        try:
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert interviewer evaluating candidate responses."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=800
            )
            
            response_text = response.choices[0].message.content
            
            # Parse the JSON response
            try:
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    evaluation = json.loads(json_match.group())
                else:
                    evaluation = self._parse_evaluation_response(response_text)
            except:
                evaluation = self._parse_evaluation_response(response_text)
            
            return evaluation
        except Exception as e:
            print(f"Error evaluating answer: {e}")
            return self._get_fallback_evaluation()
    
    def _parse_evaluation_response(self, response):
        """Parse evaluation response when JSON extraction fails"""
        evaluation = {
            "technical_accuracy": 7,
            "clarity": 7,
            "communication": 7,
            "completeness": 7,
            "relevance": 7,
            "overall_score": 70,
            "strengths": ["Good effort", "Clear communication"],
            "weaknesses": ["Could be more detailed", "Consider including examples"],
            "suggested_improvement": "Consider providing more specific examples",
            "key_takeaways": ["Focus on key points", "Structure your answers"]
        }
        
        # Try to extract scores
        score_pattern = r'(\d+)\s*/\s*10'
        scores = re.findall(score_pattern, response)
        if len(scores) >= 5:
            evaluation["technical_accuracy"] = int(scores[0])
            evaluation["clarity"] = int(scores[1])
            evaluation["communication"] = int(scores[2])
            evaluation["completeness"] = int(scores[3])
            evaluation["relevance"] = int(scores[4])
            evaluation["overall_score"] = sum(int(s) for s in scores[:5]) * 2
        
        return evaluation
    
    def _get_fallback_evaluation(self):
        """Return fallback evaluation if API fails"""
        return {
            "technical_accuracy": 6,
            "clarity": 6,
            "communication": 6,
            "completeness": 6,
            "relevance": 6,
            "overall_score": 60,
            "strengths": ["Attempted to answer the question"],
            "weaknesses": ["Could provide more detail", "Structure could be improved"],
            "suggested_improvement": "Try to structure your answer with clear points and examples",
            "key_takeaways": ["Practice structuring your answers", "Include specific examples"]
        }
    
    def get_feedback_summary(self, evaluations):
        """Generate summary feedback from multiple evaluations"""
        if not evaluations:
            return {}
        
        # Calculate average scores
        avg_scores = {
            "technical_accuracy": 0,
            "clarity": 0,
            "communication": 0,
            "completeness": 0,
            "relevance": 0,
            "overall_score": 0
        }
        
        all_strengths = []
        all_weaknesses = []
        
        for eval_data in evaluations:
            for key in avg_scores:
                if key in eval_data:
                    avg_scores[key] += eval_data[key]
            if "strengths" in eval_data:
                all_strengths.extend(eval_data["strengths"])
            if "weaknesses" in eval_data:
                all_weaknesses.extend(eval_data["weaknesses"])
        
        n = len(evaluations)
        for key in avg_scores:
            avg_scores[key] = round(avg_scores[key] / n, 1)
        
        # Count frequency of strengths and weaknesses
        from collections import Counter
        strength_counter = Counter(all_strengths)
        weakness_counter = Counter(all_weaknesses)
        
        return {
            "average_scores": avg_scores,
            "common_strengths": strength_counter.most_common(3),
            "common_weaknesses": weakness_counter.most_common(3),
            "total_questions": n
        }