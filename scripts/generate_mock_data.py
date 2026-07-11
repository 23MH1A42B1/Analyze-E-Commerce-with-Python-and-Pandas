import pandas as pd
import numpy as np
import os

# Set seed for reproducibility
np.random.seed(42)

# Number of users
N_USERS = 10000

def generate_data():
    # 1. Generate Users
    user_ids = np.arange(1, N_USERS + 1)
    
    # Simulate a slight SRM (e.g., 50.5% Control, 49.5% Treatment) to see if it triggers
    # but let's just make it perfectly 50/50 and let random variation happen
    groups = np.random.choice(['Control', 'Treatment'], size=N_USERS, p=[0.5, 0.5])
    
    # Covariates
    devices = np.random.choice(['Mobile', 'Desktop'], size=N_USERS, p=[0.6, 0.4])
    sources = np.random.choice(['Organic', 'Paid', 'Direct'], size=N_USERS, p=[0.4, 0.4, 0.2])
    tenure = np.random.randint(1, 365, size=N_USERS)
    
    users_df = pd.DataFrame({
        'user_id': user_ids,
        'group': groups,
        'device_type': devices,
        'traffic_source': sources,
        'user_tenure': tenure
    })
    
    # 2. Generate Sessions and Funnel Steps
    # Funnel steps: 0 = Site Visit, 1 = Add to Cart, 2 = Checkout, 3 = Purchase
    # Base probabilities for Control
    # Desktop converts better generally
    # Treatment improves Mobile, but hurts Desktop
    
    steps = []
    revenues = []
    revenue_users = []
    
    for i, row in users_df.iterrows():
        is_treatment = row['group'] == 'Treatment'
        is_mobile = row['device_type'] == 'Mobile'
        
        # Determine conversion probability based on group and device
        if not is_treatment and not is_mobile:
            conv_prob = 0.08  # Control Desktop
        elif not is_treatment and is_mobile:
            conv_prob = 0.04  # Control Mobile
        elif is_treatment and not is_mobile:
            conv_prob = 0.06  # Treatment Desktop (Hurts)
        else:
            conv_prob = 0.06  # Treatment Mobile (Improves)
            
        # Funnel dropoff simulation
        rnd = np.random.rand()
        if rnd < conv_prob:
            step = 3 # Purchase
        elif rnd < conv_prob * 2.5:
            step = 2 # Checkout
        elif rnd < conv_prob * 6.0:
            step = 1 # Add to cart
        else:
            step = 0 # Visit
            
        steps.append(step)
        
        if step == 3:
            # Generate log-normal revenue to simulate right-skewed e-commerce data
            # Treatment increases AOV slightly
            mean_rev = 3.5 if is_treatment else 3.4
            sigma = 0.8
            rev = np.random.lognormal(mean=mean_rev, sigma=sigma)
            revenues.append(round(rev, 2))
            revenue_users.append(row['user_id'])
            
    sessions_df = pd.DataFrame({
        'session_id': np.arange(1, N_USERS + 1) + 100000,
        'user_id': user_ids,
        'steps_completed': steps
    })
    
    conversions_df = pd.DataFrame({
        'user_id': revenue_users,
        'revenue': revenues
    })
    
    # Ensure data directory exists
    os.makedirs('data', exist_ok=True)
    
    # Save to CSV
    users_df.to_csv('data/users.csv', index=False)
    sessions_df.to_csv('data/sessions.csv', index=False)
    conversions_df.to_csv('data/conversions.csv', index=False)
    
    print("Mock data generated successfully in data/")

if __name__ == "__main__":
    generate_data()
