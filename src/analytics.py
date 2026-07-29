# src/analytics.py
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime
from collections import defaultdict
import os

class AnalyticsEngine:
    """Handles performance analytics and dashboard generation"""
    
    def __init__(self, data_path="data/interviews/"):
        self.data_path = os.path.normpath(data_path)
        self._ensure_directory_exists()
        self.interview_history = []
        self.load_history()
    
    def _ensure_directory_exists(self):
        """Ensure the directory exists and is a directory, not a file"""
        # Check if path exists and is a file - delete it if so
        if os.path.exists(self.data_path) and os.path.isfile(self.data_path):
            print(f"Removing file that conflicts with directory: {self.data_path}")
            try:
                os.remove(self.data_path)
            except Exception as e:
                print(f"Could not remove file: {e}")
        
        # Create directory if it doesn't exist
        if not os.path.exists(self.data_path):
            try:
                os.makedirs(self.data_path, exist_ok=True)
                print(f"Created directory: {self.data_path}")
            except Exception as e:
                print(f"Error creating directory {self.data_path}: {e}")
    
    def load_history(self):
        """Load interview history from storage"""
        try:
            if os.path.exists(self.data_path) and os.path.isdir(self.data_path):
                for file in os.listdir(self.data_path):
                    if file.endswith('.json'):
                        try:
                            filepath = os.path.join(self.data_path, file)
                            with open(filepath, 'r') as f:
                                data = json.load(f)
                                self.interview_history.append(data)
                        except Exception as e:
                            print(f"Error loading {file}: {e}")
        except Exception as e:
            print(f"Error loading history: {e}")
    
    def save_interview(self, interview_data):
        """Save interview data to storage"""
        try:
            # Ensure directory exists
            self._ensure_directory_exists()
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.data_path, f"interview_{timestamp}.json")
            
            # Save the file
            with open(filename, 'w') as f:
                json.dump(interview_data, f, indent=2)
            self.interview_history.append(interview_data)
            print(f"Interview saved: {filename}")
        except Exception as e:
            print(f"Error saving interview: {e}")
    
    def get_performance_metrics(self, user_id=None):
        """Get comprehensive performance metrics"""
        history = self.interview_history
        if user_id:
            history = [h for h in history if h.get('user_id') == user_id]
        
        if not history:
            return {}
        
        # Calculate metrics
        total_interviews = len(history)
        avg_scores = []
        topic_scores = defaultdict(list)
        
        for interview in history:
            if 'summary' in interview:
                summary = interview['summary']
                avg_scores.append(summary.get('average_scores', {}).get('overall_score', 0))
                
                # Extract topic scores
                for answer in interview.get('answers', []):
                    topic = answer.get('topic', 'General')
                    if 'evaluation' in answer:
                        eval_data = answer['evaluation']
                        score = eval_data.get('overall_score', 0)
                        topic_scores[topic].append(score)
        
        # Calculate averages
        avg_topic_scores = {
            topic: sum(scores) / len(scores) 
            for topic, scores in topic_scores.items()
        }
        
        return {
            "total_interviews": total_interviews,
            "average_score": sum(avg_scores) / len(avg_scores) if avg_scores else 0,
            "best_score": max(avg_scores) if avg_scores else 0,
            "worst_score": min(avg_scores) if avg_scores else 0,
            "topic_performance": avg_topic_scores,
            "total_questions": sum(len(h.get('answers', [])) for h in history)
        }
    
    def create_analytics_dashboard(self, user_id=None):
        """Create an interactive analytics dashboard"""
        metrics = self.get_performance_metrics(user_id)
        
        if not metrics or metrics.get('total_interviews', 0) == 0:
            return None
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'Interview Scores Over Time',
                'Topic Performance',
                'Overall Metrics',
                'Progress Tracking'
            ),
            specs=[
                [{"type": "scatter"}, {"type": "pie"}],
                [{"type": "indicator"}, {"type": "bar"}]
            ]
        )
        
        # Score trend - get user-specific history
        history = self.interview_history
        if user_id:
            history = [h for h in history if h.get('user_id') == user_id]
        
        if history:
            scores = []
            dates = []
            for h in history:
                if 'summary' in h and 'average_scores' in h['summary']:
                    scores.append(h['summary']['average_scores'].get('overall_score', 0))
                    # Try to get date from timestamp or use index
                    date_str = h.get('timestamp', '')
                    if date_str:
                        try:
                            dates.append(date_str[:10])
                        except:
                            dates.append(f"Interview {len(dates)+1}")
                    else:
                        dates.append(f"Interview {len(dates)+1}")
            
            if scores:
                fig.add_trace(
                    go.Scatter(x=dates, y=scores, mode='lines+markers', name='Score'),
                    row=1, col=1
                )
        
        # Topic performance pie chart
        if metrics.get('topic_performance'):
            topics = list(metrics['topic_performance'].keys())
            scores = list(metrics['topic_performance'].values())
            if topics and scores:
                fig.add_trace(
                    go.Pie(labels=topics, values=scores, name='Topic Performance'),
                    row=1, col=2
                )
        
        # Overall score indicator
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=metrics.get('average_score', 0),
                title={'text': "Average Score"},
                gauge={'axis': {'range': [None, 100]}}
            ),
            row=2, col=1
        )
        
        # Progress bar
        if metrics.get('total_interviews', 0) > 0:
            fig.add_trace(
                go.Bar(
                    x=['Interviews', 'Questions'],
                    y=[metrics['total_interviews'], metrics.get('total_questions', 0)],
                    name='Progress'
                ),
                row=2, col=2
            )
        
        fig.update_layout(height=800, showlegend=True)
        
        return fig
    
    def generate_report(self, interview_summary):
        """Generate a detailed interview report"""
        if not interview_summary:
            return "No data available for report generation."
        
        report = []
        report.append("=" * 50)
        report.append("INTERVIEW PERFORMANCE REPORT")
        report.append("=" * 50)
        
        # Overall metrics
        avg_scores = interview_summary.get('average_scores', {})
        report.append(f"\nOverall Score: {avg_scores.get('overall_score', 0)}/100")
        report.append(f"Technical Accuracy: {avg_scores.get('technical_accuracy', 0)}/10")
        report.append(f"Clarity: {avg_scores.get('clarity', 0)}/10")
        report.append(f"Communication: {avg_scores.get('communication', 0)}/10")
        report.append(f"Completeness: {avg_scores.get('completeness', 0)}/10")
        report.append(f"Relevance: {avg_scores.get('relevance', 0)}/10")
        
        # Strengths
        report.append("\n" + "=" * 30)
        report.append("STRENGTHS")
        report.append("=" * 30)
        for strength, count in interview_summary.get('common_strengths', []):
            report.append(f"✓ {strength}")
        
        # Areas for improvement
        report.append("\n" + "=" * 30)
        report.append("AREAS FOR IMPROVEMENT")
        report.append("=" * 30)
        for weakness, count in interview_summary.get('common_weaknesses', []):
            report.append(f"✗ {weakness}")
        
        # Recommendations
        report.append("\n" + "=" * 30)
        report.append("RECOMMENDATIONS")
        report.append("=" * 30)
        report.append("1. Focus on strengthening weak areas identified above")
        report.append("2. Practice with more interview questions in your domain")
        report.append("3. Work on structuring your answers more clearly")
        report.append("4. Include more specific examples in your responses")
        report.append("5. Review fundamental concepts in your area of expertise")
        
        return "\n".join(report)