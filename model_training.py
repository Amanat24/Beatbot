import pandas as pd
import nltk
from nltk.stem.porter import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os

# Download NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

def main():
    print("Starting model training...")
    
    # Load dataset
    print("Loading dataset...")
    df = pd.read_csv("data/spotify_millsongdata.csv")
    print(f"Original dataset shape: {df.shape}")
    
    # Data exploration
    print("\nDataset Info:")
    print(df.head())
    print(f"\nMissing values: {df.isnull().sum()}")
    
    # Sample data and preprocess
    print("\nSampling data...")
    df = df.sample(5000, random_state=42).drop('link', axis=1).reset_index(drop=True)
    print(f"Sampled dataset shape: {df.shape}")
    
    # Text preprocessing
    print("Preprocessing text...")
    df['text'] = df['text'].str.lower().replace(r'^\w\s', ' ', regex=True).replace(r'\n', ' ', regex=True)
    
    # Tokenization and stemming
    print("Tokenizing and stemming...")
    stemmer = PorterStemmer()
    
    def tokenization(txt):
        tokens = nltk.word_tokenize(txt)
        stemming = [stemmer.stem(w) for w in tokens]
        return " ".join(stemming)
    
    df['text'] = df['text'].apply(lambda x: tokenization(x))
    
    # Create TF-IDF matrix
    print("Creating TF-IDF matrix...")
    tfidvector = TfidfVectorizer(analyzer='word', stop_words='english')
    matrix = tfidvector.fit_transform(df['text'])
    
    # Calculate cosine similarity
    print("Calculating cosine similarity...")
    similarity = cosine_similarity(matrix)
    
    # Save model and data
    print("Saving model and data...")
    with open('similarity.pkl', 'wb') as f:
        pickle.dump(similarity, f)
    
    with open('df.pkl', 'wb') as f:
        pickle.dump(df, f)
    
    print("Model training completed successfully!")
    print(f"Similarity matrix shape: {similarity.shape}")
    print(f"DataFrame shape: {df.shape}")
    
    # Test recommendation
    def recommendation(song_name):
        try:
            idx = df[df['song'] == song_name].index[0]
            distances = sorted(list(enumerate(similarity[idx])), reverse=True, key=lambda x: x[1])
            songs = []
            for m_id in distances[1:6]:  # Get top 5 recommendations
                songs.append(df.iloc[m_id[0]].song)
            return songs
        except IndexError:
            return f"Song '{song_name}' not found in dataset"
        except Exception as e:
            return f"Error: {str(e)}"
    
    # Test with a sample song
    test_song = df.iloc[0]['song']
    print(f"\nTesting recommendation for: {test_song}")
    recommendations = recommendation(test_song)
    print("Recommendations:", recommendations)

if __name__ == "__main__":
    main()