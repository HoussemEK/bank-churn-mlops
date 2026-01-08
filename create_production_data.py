import pandas as pd
import numpy as np

np.random.seed(42)
n_samples = 5000

# Generate drifted data : Customers are older on average and have higher balances
data = {
    'CreditScore': np.random.randint(300, 850, n_samples),
    'Age': np.random.randint(30, 90, n_samples),  # Drifted : older
    'Tenure': np.random.randint(0, 11, n_samples),
    'Balance': np.random.uniform(50000, 250000, n_samples), # Drifted : higher
    'NumOfProducts': np.random.randint(1, 4, n_samples),
    'HasCrCard': np.random.choice([0, 1], n_samples),
    'IsActiveMember': np.random.choice([0, 1], n_samples),
    'EstimatedSalary': np.random.uniform(20000, 150000, n_samples),
    'Geography_Germany': np.random.choice([0, 1], n_samples),
    'Geography_Spain': np.random.choice([0, 1], n_samples),
}

df = pd.DataFrame(data)
df.to_csv('data/production_data.csv', index=False)
print(f"Production dataset cree : {len(df)} lignes")
