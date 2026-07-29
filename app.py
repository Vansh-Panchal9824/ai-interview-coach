# app.py
import streamlit as st
import os
from dotenv import load_dotenv
from src.auth import AuthManager
from src.interview_engine import InterviewEngine
from src.analytics import AnalyticsEngine
from src.mcq_engine import MCQEngine
from src.hr_engine import HREngine
import pandas as pd
from datetime import datetime

# Load environment variables
load_dotenv()

# Ensure required directories exist
from src.utils import ensure_directory
ensure_directory("data/users/")
ensure_directory("data/interviews/")

# Initialize session state
if 'auth_manager' not in st.session_state:
    st.session_state.auth_manager = AuthManager()

if 'interview_engine' not in st.session_state:
    st.session_state.interview_engine = None

if 'analytics_engine' not in st.session_state:
    st.session_state.analytics_engine = AnalyticsEngine()

if 'mcq_engine' not in st.session_state:
    st.session_state.mcq_engine = None

if 'hr_engine' not in st.session_state:
    st.session_state.hr_engine = None

if 'current_user' not in st.session_state:
    st.session_state.current_user = None

if 'is_authenticated' not in st.session_state:
    st.session_state.is_authenticated = False

if 'selected_tab' not in st.session_state:
    st.session_state.selected_tab = "Interview"

# MCQ session states
if 'mcq_questions' not in st.session_state:
    st.session_state.mcq_questions = None
if 'mcq_answers' not in st.session_state:
    st.session_state.mcq_answers = {}
if 'mcq_current' not in st.session_state:
    st.session_state.mcq_current = 0
if 'mcq_completed' not in st.session_state:
    st.session_state.mcq_completed = False
if 'mcq_results' not in st.session_state:
    st.session_state.mcq_results = None

# HR session states
if 'hr_questions' not in st.session_state:
    st.session_state.hr_questions = None
if 'hr_current' not in st.session_state:
    st.session_state.hr_current = 0
if 'hr_answers' not in st.session_state:
    st.session_state.hr_answers = []
if 'hr_completed' not in st.session_state:
    st.session_state.hr_completed = False

# Page configuration
st.set_page_config(
    page_title="AI Interview Preparation Coach",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .score-box {
        padding: 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 0.5rem;
        text-align: center;
        margin: 1rem 0;
    }
    .question-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #007bff;
        margin: 1rem 0;
    }
    .stButton > button {
        width: 100%;
        border-radius: 0.5rem;
        padding: 0.5rem;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

def show_login_page():
    """Display login page"""
    st.markdown('<h1 class="main-header">🎯 AI Interview Preparation Coach</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Welcome Back!")
        
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login", use_container_width=True)
                
                if submit:
                    if username and password:
                        success, message = st.session_state.auth_manager.login_user(username, password)
                        if success:
                            st.session_state.current_user = username
                            st.session_state.is_authenticated = True
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                    else:
                        st.warning("Please enter username and password")
        
        with tab2:
            with st.form("register_form"):
                new_username = st.text_input("Choose a Username")
                new_email = st.text_input("Email")
                full_name = st.text_input("Full Name")
                new_password = st.text_input("Create Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                experience_level = st.slider("Years of Experience", 0, 20, 2)
                skills = st.text_input("Skills (comma-separated)", "Python, JavaScript, SQL")
                target_roles = st.text_input("Target Roles (comma-separated)", "Software Engineer")
                
                submit = st.form_submit_button("Register", use_container_width=True)
                
                if submit:
                    if new_password != confirm_password:
                        st.error("Passwords do not match")
                    elif new_username and new_password and new_email:
                        skills_list = [s.strip() for s in skills.split(',') if s.strip()]
                        roles_list = [r.strip() for r in target_roles.split(',') if r.strip()]
                        
                        success, message = st.session_state.auth_manager.register_user(
                            username=new_username,
                            password=new_password,
                            email=new_email,
                            full_name=full_name,
                            experience_level=experience_level,
                            skills=skills_list,
                            target_roles=roles_list
                        )
                        
                        if success:
                            st.success(message)
                            st.info("Please login with your new credentials")
                        else:
                            st.error(message)
                    else:
                        st.warning("Please fill all required fields")

def show_interview_page():
    """Display interview page"""
    st.markdown('<h1 class="main-header">🎯 AI Interview Preparation Coach</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 👤 Profile")
        user_profile = st.session_state.auth_manager.get_user_profile()
        if user_profile:
            st.write(f"**Name:** {user_profile.get('full_name', 'N/A')}")
            st.write(f"**Username:** {user_profile.get('username', 'N/A')}")
            st.write(f"**Experience:** {user_profile.get('profile', {}).get('experience_level', 0)} years")
            
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.auth_manager.logout()
                st.session_state.is_authenticated = False
                st.session_state.current_user = None
                st.rerun()
        
        st.markdown("---")
        
        # Interview mode selection - CODING INTERVIEW REMOVED
        interview_mode = st.selectbox(
            "Select Interview Mode",
            ["Technical Interview", "HR Interview", "MCQ Test"]
        )
        
        # ============================================================
        # MCQ TEST SETTINGS
        # ============================================================
        if interview_mode == "MCQ Test":
            st.markdown("### MCQ Test Settings")
            job_role = st.text_input("Job Role", "Software Engineer")
            num_questions = st.slider("Number of Questions", 10, 50, 40)
            difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"])
            include_aptitude = st.checkbox("Include Aptitude Questions", True)
            include_technical = st.checkbox("Include Technical Questions", True)
            
            if st.button("🎬 Start MCQ Test", type="primary", use_container_width=True):
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key or api_key == "your_openai_api_key_here":
                    st.error("⚠️ Please set your OpenAI API key in the .env file")
                else:
                    st.session_state.mcq_engine = MCQEngine(api_key)
                    questions = st.session_state.mcq_engine.generate_mcq_test(
                        job_role=job_role,
                        num_questions=num_questions,
                        include_aptitude=include_aptitude,
                        include_technical=include_technical,
                        difficulty=difficulty
                    )
                    st.session_state.mcq_questions = questions
                    st.session_state.mcq_answers = {}
                    st.session_state.mcq_current = 0
                    st.session_state.mcq_completed = False
                    st.session_state.mcq_results = None
                    st.rerun()
        
        # ============================================================
        # TECHNICAL INTERVIEW SETTINGS
        # ============================================================
        elif interview_mode == "Technical Interview":
            st.markdown("### Technical Interview Settings")
            job_role = st.text_input("Job Role", "Software Engineer")
            experience_level = st.slider("Experience Level (Years)", 0, 15, 3)
            num_questions = st.slider("Number of Questions", 3, 10, 5)
            skills_input = st.text_input("Skills (comma-separated)", "Python, Java, Data Structures, Algorithms")
            difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"])
            
            if st.button("🎬 Start Technical Interview", type="primary", use_container_width=True):
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key or api_key == "your_openai_api_key_here":
                    st.error("⚠️ Please set your OpenAI API key in the .env file")
                else:
                    skills_list = [s.strip() for s in skills_input.split(',') if s.strip()]
                    st.session_state.interview_engine = InterviewEngine(
                        api_key=api_key,
                        job_role=job_role,
                        experience_level=experience_level,
                        skills=skills_list
                    )
                    st.session_state.interview_engine.start_interview(num_questions)
                    st.rerun()
        
        # ============================================================
        # HR INTERVIEW SETTINGS
        # ============================================================
        elif interview_mode == "HR Interview":
            st.markdown("### HR Interview Settings")
            job_role = st.text_input("Job Role", "Software Engineer")
            experience_level = st.slider("Experience Level (Years)", 0, 15, 3)
            num_questions = st.slider("Number of Questions", 5, 15, 10)
            
            if st.button("🎬 Start HR Interview", type="primary", use_container_width=True):
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key or api_key == "your_openai_api_key_here":
                    st.error("⚠️ Please set your OpenAI API key in the .env file")
                else:
                    st.session_state.hr_engine = HREngine(api_key)
                    questions = st.session_state.hr_engine.generate_hr_questions(
                        job_role=job_role,
                        num_questions=num_questions,
                        experience_level=experience_level
                    )
                    st.session_state.hr_questions = questions
                    st.session_state.hr_current = 0
                    st.session_state.hr_answers = []
                    st.session_state.hr_completed = False
                    st.rerun()
    
    # ============================================================
    # MAIN CONTENT - Show appropriate interface
    # ============================================================
    
    # Check if MCQ is active
    if st.session_state.mcq_questions:
        show_mcq_interface()
    
    # Check if HR is active
    elif st.session_state.hr_questions:
        show_hr_interface()
    
    # Check if Technical Interview is active
    elif st.session_state.interview_engine:
        show_technical_interface()
    
    # Show welcome page
    else:
        show_welcome_page()

def show_welcome_page():
    """Show welcome page"""
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ## 🎯 Welcome to AI Interview Preparation Coach!
        
        ### Choose Your Interview Mode:
        
        **1. Technical Interview** 💻
        - Role-specific technical questions
        - Real-time feedback on answers
        - Score and improvement suggestions
        
        **2. HR Interview** 👔
        - Behavioral and situational questions
        - STAR method evaluation
        - Communication and soft skills assessment
        
        **3. MCQ Test** 📝
        - Aptitude + technical questions
        - Instant results and explanations
        - Topic-wise performance analysis
        
        ### How to Start:
        1. Select an interview mode from the sidebar
        2. Configure your settings
        3. Click "Start" and begin your preparation!
        """)
    
    with col2:
        st.markdown("### 📊 Quick Stats")
        if st.session_state.is_authenticated:
            analytics = st.session_state.analytics_engine
            metrics = analytics.get_performance_metrics(st.session_state.current_user)
            
            if metrics and metrics.get('total_interviews', 0) > 0:
                st.metric("Total Interviews", metrics.get('total_interviews', 0))
                st.metric("Average Score", f"{metrics.get('average_score', 0):.1f}/100")
                st.metric("Best Score", f"{metrics.get('best_score', 0):.1f}/100")
            else:
                st.info("No interviews completed yet.")

def show_mcq_interface():
    """Display MCQ test interface"""
    questions = st.session_state.mcq_questions
    
    if not st.session_state.mcq_completed:
        current_idx = st.session_state.mcq_current
        
        if current_idx < len(questions):
            question = questions[current_idx]
            
            st.markdown(f"### MCQ Test Progress: {current_idx + 1}/{len(questions)}")
            st.progress(current_idx / len(questions))
            
            st.markdown(f"""
            <div class='question-card'>
                <h4>Question {current_idx + 1}</h4>
                <p><strong>Type:</strong> {question.get('type', 'aptitude').title()}</p>
                <p><strong>Topic:</strong> {question.get('topic', 'General')}</p>
                <p><strong>Difficulty:</strong> {question.get('difficulty', 'Medium')}</p>
                <p>{question.get('question', '')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            options = question.get('options', [])
            selected = st.radio("Select your answer:", options, key=f"mcq_{current_idx}")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Submit Answer", type="primary", use_container_width=True):
                    if selected:
                        st.session_state.mcq_answers[str(current_idx)] = selected
                        st.session_state.mcq_current = current_idx + 1
                        st.rerun()
                    else:
                        st.warning("Please select an answer")
            
            with col2:
                if st.button("Skip Question", use_container_width=True):
                    st.session_state.mcq_current = current_idx + 1
                    st.rerun()
        else:
            st.session_state.mcq_completed = True
            results = st.session_state.mcq_engine.evaluate_mcq_answers(
                questions, 
                st.session_state.mcq_answers
            )
            st.session_state.mcq_results = results
            st.rerun()
    else:
        # Show results
        results = st.session_state.mcq_results
        if results:
            st.balloons()
            st.markdown("## 📊 MCQ Test Results")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Questions", results['total'])
            with col2:
                st.metric("Correct", results['correct'])
            with col3:
                st.metric("Wrong", results['wrong'])
            with col4:
                st.metric("Score", f"{results['score_percentage']:.1f}%")
            
            st.markdown(f"""
            <div class='score-box'>
                <h2>Score: {results['score_percentage']:.1f}%</h2>
                <p>{results.get('feedback', '')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            with st.expander("📝 View Detailed Answers", expanded=True):
                for i, result in enumerate(results['results']):
                    is_correct = result['is_correct']
                    icon = "✅" if is_correct else "❌"
                    
                    st.markdown(f"""
                    <div class='question-card'>
                        <h4>{icon} Question {i+1}</h4>
                        <p>{result['question']}</p>
                        <p><strong>Your Answer:</strong> {result['user_answer']}</p>
                        <p><strong>Correct Answer:</strong> {result['correct_answer']}</p>
                        <p><strong>Explanation:</strong> {result['explanation']}</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Retake Test", use_container_width=True):
                    st.session_state.mcq_questions = None
                    st.session_state.mcq_answers = {}
                    st.session_state.mcq_current = 0
                    st.session_state.mcq_completed = False
                    st.session_state.mcq_results = None
                    st.rerun()
            
            with col2:
                if st.button("🏠 Back to Home", use_container_width=True):
                    st.session_state.mcq_questions = None
                    st.session_state.mcq_answers = {}
                    st.session_state.mcq_current = 0
                    st.session_state.mcq_completed = False
                    st.session_state.mcq_results = None
                    st.rerun()

def show_hr_interface():
    """Display HR interview interface"""
    questions = st.session_state.hr_questions
    current_idx = st.session_state.hr_current
    
    if not st.session_state.hr_completed and current_idx < len(questions):
        question = questions[current_idx]
        
        st.markdown(f"### HR Interview Progress: {current_idx + 1}/{len(questions)}")
        st.progress(current_idx / len(questions))
        
        st.markdown(f"""
        <div class='question-card'>
            <h4>Question {current_idx + 1}</h4>
            <p><strong>Category:</strong> {question.get('category', 'General')}</p>
            <p><strong>Difficulty:</strong> {question.get('difficulty', 'Medium')}</p>
            <p>{question.get('question', '')}</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("💡 Tip: Use the STAR Method"):
            st.markdown("""
            **S** - Situation: Set the context
            **T** - Task: What was your responsibility?
            **A** - Action: What did you do?
            **R** - Result: What was the outcome?
            """)
        
        answer = st.text_area("Your Answer:", height=200, key=f"hr_answer_{current_idx}")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Submit Answer", type="primary", use_container_width=True):
                if answer.strip():
                    with st.spinner("Evaluating your answer..."):
                        evaluation = st.session_state.hr_engine.evaluate_hr_answer(
                            question.get('question', ''),
                            answer,
                            "HR Interview",
                            3
                        )
                    
                    st.session_state.hr_answers.append({
                        'question': question,
                        'answer': answer,
                        'evaluation': evaluation
                    })
                    
                    st.session_state.hr_current = current_idx + 1
                    if st.session_state.hr_current >= len(questions):
                        st.session_state.hr_completed = True
                    st.rerun()
                else:
                    st.warning("Please provide an answer")
        
        with col2:
            if st.button("⏭️ Skip", use_container_width=True):
                st.session_state.hr_current = current_idx + 1
                if st.session_state.hr_current >= len(questions):
                    st.session_state.hr_completed = True
                st.rerun()
    
    else:
        # Show results
        st.balloons()
        st.markdown("## 📊 HR Interview Results")
        
        total_score = 0
        for answer in st.session_state.hr_answers:
            total_score += answer.get('evaluation', {}).get('overall_score', 0)
        
        avg_score = total_score / len(st.session_state.hr_answers) if st.session_state.hr_answers else 0
        st.metric("Average Score", f"{avg_score:.1f}%")
        
        with st.expander("📝 View Detailed Feedback", expanded=True):
            for i, answer_data in enumerate(st.session_state.hr_answers):
                question = answer_data.get('question', {})
                evaluation = answer_data.get('evaluation', {})
                
                st.markdown(f"""
                <div class='question-card'>
                    <h4>Question {i+1}: {question.get('question', '')}</h4>
                    <p><strong>Score:</strong> {evaluation.get('overall_score', 0)}%</p>
                    
                    <h5>STAR Method Analysis:</h5>
                    <p><strong>Situation:</strong> {evaluation.get('star_method', {}).get('situation', 'N/A')}</p>
                    <p><strong>Task:</strong> {evaluation.get('star_method', {}).get('task', 'N/A')}</p>
                    <p><strong>Action:</strong> {evaluation.get('star_method', {}).get('action', 'N/A')}</p>
                    <p><strong>Result:</strong> {evaluation.get('star_method', {}).get('result', 'N/A')}</p>
                </div>
                """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Retry HR Interview", use_container_width=True):
                st.session_state.hr_questions = None
                st.session_state.hr_current = 0
                st.session_state.hr_answers = []
                st.session_state.hr_completed = False
                st.rerun()
        
        with col2:
            if st.button("🏠 Back to Home", use_container_width=True):
                st.session_state.hr_questions = None
                st.session_state.hr_current = 0
                st.session_state.hr_answers = []
                st.session_state.hr_completed = False
                st.rerun()

def show_technical_interface():
    """Display technical interview interface"""
    engine = st.session_state.interview_engine
    current_q = engine.get_current_question()
    
    if current_q:
        st.markdown(f"### Question {current_q['index']} of {current_q['total']}")
        st.progress((current_q['index'] - 1) / current_q['total'])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"**Type:** {current_q['type']}")
        with col2:
            st.markdown(f"**Difficulty:** {current_q['difficulty']}")
        with col3:
            st.markdown(f"**Topic:** {current_q['topic']}")
        
        st.markdown("---")
        st.markdown(f"### 📝 {current_q['question']}")
        st.markdown("---")
        
        answer = st.text_area("Your Answer:", height=200, key="technical_answer_input")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            if st.button("📤 Submit Answer", type="primary", use_container_width=True):
                if answer.strip():
                    with st.spinner("Evaluating your answer..."):
                        result = engine.submit_answer(answer)
                        evaluation = result.get('evaluation', {})
                        
                        score = evaluation.get('overall_score', 0)
                        st.markdown(f"""
                        <div class='score-box'>
                            <h2>Score: {score}/100</h2>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown("#### 💪 Strengths")
                            for strength in evaluation.get('strengths', []):
                                st.success(f"✓ {strength}")
                        
                        with col2:
                            st.markdown("#### 📈 Areas for Improvement")
                            for weakness in evaluation.get('weaknesses', []):
                                st.warning(f"⚠ {weakness}")
                        
                        if result.get('is_complete'):
                            st.success("🎉 Interview Complete!")
                            if st.button("📊 View Results", use_container_width=True):
                                st.rerun()
                        else:
                            if st.button("➡️ Next Question", use_container_width=True):
                                st.rerun()
                else:
                    st.warning("Please provide an answer")
        
        with col2:
            if st.button("🔄 Restart", use_container_width=True):
                st.session_state.interview_engine = None
                st.rerun()
    else:
        st.markdown("## 🎉 Interview Complete!")
        st.balloons()
        
        with st.spinner("Generating summary..."):
            summary = engine.generate_interview_summary()
            
            if summary:
                st.markdown("### 📊 Interview Summary")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Overall Score", f"{summary.get('average_scores', {}).get('overall_score', 0)}/100")
                with col2:
                    st.metric("Questions Answered", len(engine.answers))
                with col3:
                    st.metric("Technical Accuracy", f"{summary.get('average_scores', {}).get('technical_accuracy', 0)}/10")
                
                interview_data = {
                    "user_id": st.session_state.current_user,
                    "timestamp": datetime.now().isoformat(),
                    "job_role": engine.job_role,
                    "experience_level": engine.experience_level,
                    "answers": engine.answers,
                    "summary": summary
                }
                
                st.session_state.analytics_engine.save_interview(interview_data)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("🔄 New Interview", use_container_width=True):
                        st.session_state.interview_engine = None
                        st.rerun()
                with col2:
                    if st.button("📊 View Analytics", use_container_width=True):
                        st.session_state.selected_tab = "Analytics"
                        st.rerun()
                with col3:
                    if st.button("📝 Full Report", use_container_width=True):
                        report = st.session_state.analytics_engine.generate_report(summary)
                        st.code(report, language="text")

def show_analytics_page():
    """Display analytics dashboard"""
    st.markdown('<h1 class="main-header">📊 Performance Analytics</h1>', unsafe_allow_html=True)
    
    if st.session_state.is_authenticated:
        analytics = st.session_state.analytics_engine
        metrics = analytics.get_performance_metrics(st.session_state.current_user)
        
        if not metrics or metrics.get('total_interviews', 0) == 0:
            st.info("📊 No interview data available. Complete some interviews to see analytics!")
            return
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Interviews", metrics.get('total_interviews', 0))
        with col2:
            st.metric("Average Score", f"{metrics.get('average_score', 0):.1f}/100")
        with col3:
            st.metric("Best Score", f"{metrics.get('best_score', 0):.1f}/100")
        with col4:
            st.metric("Total Questions", metrics.get('total_questions', 0))
        
        fig = analytics.create_analytics_dashboard(st.session_state.current_user)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

def show_profile_page():
    """Display user profile page"""
    st.markdown('<h1 class="main-header">👤 Profile</h1>', unsafe_allow_html=True)
    
    user_profile = st.session_state.auth_manager.get_user_profile()
    if user_profile:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Personal Information")
            st.markdown(f"**Full Name:** {user_profile.get('full_name', 'N/A')}")
            st.markdown(f"**Username:** {user_profile.get('username', 'N/A')}")
            st.markdown(f"**Email:** {user_profile.get('email', 'N/A')}")
            st.markdown(f"**Member Since:** {user_profile.get('created_at', 'N/A')[:10]}")
        
        with col2:
            st.markdown("### Professional Information")
            profile = user_profile.get('profile', {})
            st.markdown(f"**Experience:** {profile.get('experience_level', 0)} years")
            st.markdown(f"**Skills:** {', '.join(profile.get('skills', []))}")
            st.markdown(f"**Target Roles:** {', '.join(profile.get('target_roles', []))}")
        
        st.markdown("### 📊 Interview Statistics")
        analytics = st.session_state.analytics_engine
        metrics = analytics.get_performance_metrics(st.session_state.current_user)
        
        if metrics and metrics.get('total_interviews', 0) > 0:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Interviews", metrics['total_interviews'])
            with col2:
                st.metric("Average Score", f"{metrics['average_score']:.1f}/100")
            with col3:
                st.metric("Best Score", f"{metrics['best_score']:.1f}/100")
        else:
            st.info("No interview data available yet.")

def main():
    """Main application entry point"""
    if not st.session_state.is_authenticated:
        show_login_page()
    else:
        tabs = ["🎯 Interview", "📊 Analytics", "👤 Profile"]
        selected_tab = st.sidebar.radio("Navigate", tabs, index=0)
        st.session_state.selected_tab = selected_tab
        
        if selected_tab == "🎯 Interview":
            show_interview_page()
        elif selected_tab == "📊 Analytics":
            show_analytics_page()
        else:
            show_profile_page()

if __name__ == "__main__":
    main()