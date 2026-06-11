{
 "cells": [
  {
   "cell_type": "code",
   "execution_count": 1,
   "id": "48d14b11-55f3-497d-823f-851d4c637eca",
   "metadata": {},
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "Loading data...\n",
      "Training on 1728 rows with 25 features...\n",
      "model.pkl saved successfully!\n",
      "You can now run the API with: uvicorn app.main:app --reload\n"
     ]
    }
   ],
   "source": [
    "# train_model.py\n",
    "# Run this script to train and save the model from scratch\n",
    "# This makes the project fully reproducible without needing\n",
    "# a pre-trained model.pkl\n",
    "\n",
    "import pandas as pd\n",
    "import numpy as np\n",
    "from sklearn.ensemble import RandomForestClassifier\n",
    "from sklearn.preprocessing import LabelEncoder\n",
    "import pickle\n",
    "import os\n",
    "\n",
    "print(\"Loading data...\")\n",
    "\n",
    "# Load modeling snapshot\n",
    "df = pd.read_csv('data/rfm_modeling_snapshot.csv')\n",
    "\n",
    "# Fill missing loyalty tier\n",
    "df['loyalty_tier'] = df['loyalty_tier'].fillna('Not Enrolled')\n",
    "\n",
    "# Categorical columns to encode\n",
    "cat_cols = ['city_tier', 'age_group', 'acquisition_channel',\n",
    "            'loyalty_tier', 'preferred_category', 'marketing_consent']\n",
    "\n",
    "# Encode categorical columns\n",
    "le = LabelEncoder()\n",
    "for col in cat_cols:\n",
    "    df[col] = le.fit_transform(df[col].astype(str))\n",
    "\n",
    "# Columns to drop\n",
    "cols_to_drop = ['customer_id', 'snapshot_date', 'churn_next_60d', 'split']\n",
    "\n",
    "# Feature columns\n",
    "feature_cols = [col for col in df.columns if col not in cols_to_drop]\n",
    "\n",
    "# Train split only\n",
    "train_df = df[df['split'] == 'train'].copy()\n",
    "\n",
    "X_train = train_df[feature_cols]\n",
    "y_train = train_df['churn_next_60d']\n",
    "\n",
    "print(f\"Training on {len(X_train)} rows with {len(feature_cols)} features...\")\n",
    "\n",
    "# Train model\n",
    "model = RandomForestClassifier(\n",
    "    n_estimators=100,\n",
    "    max_depth=10,\n",
    "    random_state=42,\n",
    "    class_weight='balanced'\n",
    ")\n",
    "model.fit(X_train, y_train)\n",
    "\n",
    "# Save model\n",
    "with open('model.pkl', 'wb') as f:\n",
    "    pickle.dump(model, f)\n",
    "\n",
    "print(\"model.pkl saved successfully!\")\n",
    "print(\"You can now run the API with: uvicorn app.main:app --reload\")"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "id": "6c46c533-f9a6-4bcc-80c1-a00497da1d08",
   "metadata": {},
   "outputs": [],
   "source": []
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python [conda env:base] *",
   "language": "python",
   "name": "conda-base-py"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.13.5"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}
