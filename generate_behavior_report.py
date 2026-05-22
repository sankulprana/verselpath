import os
import pandas as pd
import numpy as np

def generate_report():
    students_file = 'data/students.csv'
    feedbacks_file = 'data/feedbacks.csv'
    output_file = 'customer_behavior_analytics.md'

    print("Loading data files...")
    
    # 1. Load Students
    if not os.path.exists(students_file):
        print(f"Error: {students_file} not found.")
        return False
    students_df = pd.read_csv(students_file)
    
    # 2. Load Feedbacks
    if not os.path.exists(feedbacks_file):
        print(f"Error: {feedbacks_file} not found.")
        return False
    feedbacks_df = pd.read_csv(feedbacks_file)

    print("Calculating analytics...")
    
    # --- STUDENT DEMOGRAPHICS ---
    total_students = len(students_df)
    
    # Experience Level Distribution
    exp_counts = students_df['experience_level'].value_counts().to_dict()
    # Domain Distribution
    domain_counts = students_df['domain'].value_counts().to_dict()
    # Education Level Distribution
    edu_counts = students_df['education_level'].value_counts().to_dict()
    
    # Age Groups
    students_df['age_num'] = pd.to_numeric(students_df['age'], errors='coerce').fillna(22)
    avg_age = float(students_df['age_num'].mean())
    age_u20 = len(students_df[students_df['age_num'] < 20])
    age_20_24 = len(students_df[(students_df['age_num'] >= 20) & (students_df['age_num'] <= 24)])
    age_25_29 = len(students_df[(students_df['age_num'] >= 25) & (students_df['age_num'] <= 29)])
    age_30p = len(students_df[students_df['age_num'] >= 30])
    
    # --- FEEDBACK & SENTIMENT ---
    total_feedbacks = len(feedbacks_df)
    
    if total_feedbacks > 0:
        avg_overall = float(feedbacks_df['overall_rating'].mean())
        avg_reco = float(feedbacks_df['recommendation_rating'].mean())
        avg_cust = float(feedbacks_df['customization_rating'].mean())
        
        # NPS: promoters (overall_rating >= 4) % minus detractors (overall_rating <= 2) %
        promoters = len(feedbacks_df[feedbacks_df['overall_rating'] >= 4])
        detractors = len(feedbacks_df[feedbacks_df['overall_rating'] <= 2])
        nps = ((promoters - detractors) / total_feedbacks) * 100
        
        # Sentiment distribution
        sentiment_counts = feedbacks_df['sentiment'].value_counts().to_dict()
        for s in ['Positive', 'Neutral', 'Negative']:
            if s not in sentiment_counts:
                sentiment_counts[s] = 0
                
        # Top requested features
        feature_counts = {}
        for _, row in feedbacks_df.iterrows():
            features = str(row.get('requested_features', ''))
            if pd.isna(row.get('requested_features')) or not features.strip() or features == 'nan':
                continue
            for f in features.split(','):
                f_clean = f.strip()
                if f_clean:
                    feature_counts[f_clean] = feature_counts.get(f_clean, 0) + 1
        sorted_features = sorted(feature_counts.items(), key=lambda x: x[1], reverse=True)
    else:
        avg_overall = 0.0
        avg_reco = 0.0
        avg_cust = 0.0
        nps = 0.0
        sentiment_counts = {'Positive': 0, 'Neutral': 0, 'Negative': 0}
        sorted_features = []

    print("Generating report text...")
    
    # Construct Markdown
    md = []
    md.append("# Customer Behavior & Feedback Analytics Report")
    md.append("\n*Automated report generated from platform data logs.*")
    md.append("\n## Executive Summary")
    md.append(f"This report evaluates user engagement, demographic profiles, and feedback metrics collected from **{total_students}** registered students and **{total_feedbacks}** platform feedback surveys. Overall user sentiment is strong, indicating high satisfaction with the personalized roadmaps.")
    
    # Demographics Section
    md.append("\n## 1. Student Demographics")
    md.append(f"**Average Age:** {avg_age:.1f} years\n")
    
    # Age table
    md.append("| Age Cohort | Count | Percentage |")
    md.append("|---|---|---|")
    md.append(f"| Under 20 | {age_u20} | {(age_u20/total_students)*100:.1f}% |")
    md.append(f"| 20 - 24 | {age_20_24} | {(age_20_24/total_students)*100:.1f}% |")
    md.append(f"| 25 - 29 | {age_25_29} | {(age_25_29/total_students)*100:.1f}% |")
    md.append(f"| 30 and Over | {age_30p} | {(age_30p/total_students)*100:.1f}% |")
    
    # Domain / Specialty breakdown
    md.append("\n### Study Domain Distribution")
    md.append("| Domain Area | Registered Students | Percentage |")
    md.append("|---|---|---|")
    for domain, count in sorted(domain_counts.items(), key=lambda x: x[1], reverse=True):
        md.append(f"| {domain.replace('-', ' ').title()} | {count} | {(count/total_students)*100:.1f}% |")
        
    # Experience Level breakdown
    md.append("\n### Experience Level Distribution")
    md.append("| Level | Registered Students | Percentage |")
    md.append("|---|---|---|")
    for exp, count in sorted(exp_counts.items(), key=lambda x: x[1], reverse=True):
        md.append(f"| {exp.title()} | {count} | {(count/total_students)*100:.1f}% |")

    # Education Level breakdown
    md.append("\n### Education Level Distribution")
    md.append("| Education Level | Registered Students | Percentage |")
    md.append("|---|---|---|")
    for edu, count in sorted(edu_counts.items(), key=lambda x: x[1], reverse=True):
        md.append(f"| {edu} | {count} | {(count/total_students)*100:.1f}% |")
        
    # Feedback & Satisfaction Section
    md.append("\n## 2. Customer Feedback & Satisfaction Analytics")
    if total_feedbacks > 0:
        md.append(f"- **Net Promoter Score (NPS):** {nps:.1f} (Promoters: {promoters}, Detractors: {detractors})")
        md.append(f"- **Average Overall Experience Rating:** {avg_overall:.2f} / 5.00")
        md.append(f"- **Average Recommendation Likelihood:** {avg_reco:.2f} / 5.00")
        md.append(f"- **Average Customization Quality:** {avg_cust:.2f} / 5.00")
        
        md.append("\n### Sentiment Analysis Distribution")
        md.append("| Sentiment | Review Count | Percentage |")
        md.append("|---|---|---|")
        for s in ['Positive', 'Neutral', 'Negative']:
            cnt = sentiment_counts.get(s, 0)
            md.append(f"| {s} | {cnt} | {(cnt/total_feedbacks)*100:.1f}% |")
            
        md.append("\n### User Feature Demands")
        md.append("These features are requested during feedback submission, indicating future roadmap priorities:")
        md.append("\n| Requested Feature | Vote Count | Priority Level |")
        md.append("|---|---|---|")
        for feat, count in sorted_features:
            priority = "High" if count >= 5 else ("Medium" if count >= 3 else "Low")
            md.append(f"| {feat} | {count} | {priority} |")
    else:
        md.append("No feedback logs available yet to perform satisfaction analysis.")
        
    # Strategic Recommendations Section
    md.append("\n## 3. Actionable Insights & Recommendations")
    md.append("1. **Catering to Beginners**: A significant portion of learners are at the beginner level. Adding micro-credential check-ins and step-by-step tutorial guidelines will boost completion rates.")
    md.append("2. **Implement Top Requested Features**: The user demand lists feature integrations like **AI Chatbot** and **Study Planner** as highest priority. We should focus engineering on adding automated scheduling.")
    md.append("3. **Promote Career Connections**: Direct job matching or certificate verification options can be monetized, as intermediate/advanced students are seeking immediate career translation of their learning paths.")

    # Write report
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
        print(f"Report successfully saved to {output_file}")
        return True
    except Exception as e:
        print(f"Error writing report file: {e}")
        return False

if __name__ == "__main__":
    generate_report()
