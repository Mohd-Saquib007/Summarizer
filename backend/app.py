import os
import pickle
import requests
import tensorflow as tf
from flask import Flask, request, jsonify
from flask_cors import CORS
from tensorflow.keras.models import load_model

# Initialize the Flask application
app = Flask(__name__)
# Enable CORS for all routes, allowing the frontend to make requests
CORS(app)

# --- Model and Tokenizer Loading ---
# Load the model and tokenizers once when the application starts
# This is done outside the request handler to avoid reloading them on every request
encoder_model = None
decoder_model = None
summary_tokenizer = None
text_tokenizer = None
ml_model_status = "unloaded"

try:
    # Get the directory of the current script
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # Construct the full file paths for the models and tokenizers
    encoder_path = os.path.join(current_dir, 'encoder_model.h5')
    decoder_path = os.path.join(current_dir, 'decoder_model.h5')
    summary_tokenizer_path = os.path.join(current_dir, 'summary_tokenizer.pkl')
    text_tokenizer_path = os.path.join(current_dir, 'text_tokenizer.pkl')

    # Check if all model files exist before attempting to load
    if (not os.path.exists(encoder_path) or 
        not os.path.exists(decoder_path) or 
        not os.path.exists(summary_tokenizer_path) or
        not os.path.exists(text_tokenizer_path)):
        
        raise FileNotFoundError("One or more model/tokenizer files are missing. Please ensure 'encoder_model.h5', 'decoder_model.h5', 'summary_tokenizer.pkl', and 'text_tokenizer.pkl' are in the same directory as app.py.")

    # Load the models and tokenizers
    encoder_model = load_model(encoder_path)
    decoder_model = load_model(decoder_path)

    with open(summary_tokenizer_path, 'rb') as f:
        summary_tokenizer = pickle.load(f)

    with open(text_tokenizer_path, 'rb') as f:
        text_tokenizer = pickle.load(f)

    # Change the status to indicate the model is ready
    ml_model_status = "loaded"
    print("ML models and tokenizers loaded successfully.")

except Exception as e:
    ml_model_status = f"error: {e}"
    print(f"Error loading models or tokenizers: {e}")

# Define the summarization function that uses the loaded models
def summarize_text_with_model(long_text):
    """Performs sequence-to-sequence inference with the loaded models."""
    # 1. Tokenize input text
    input_seq = text_tokenizer.texts_to_sequences([long_text])
    input_seq = tf.keras.preprocessing.sequence.pad_sequences(input_seq, maxlen=500, padding='post')

    # 2. Encode input sequence to get initial states for the decoder
    encoder_outputs, state_h, state_c = encoder_model.predict(input_seq)

    # 3. Prepare initial states and start token for the decoder
    start_token = summary_tokenizer.word_index.get('startseq', 1)
    end_token = summary_tokenizer.word_index.get('endseq', 2)
    target_seq = tf.constant([[start_token]])
    stop_condition = False
    decoded_sentence = []
    max_summary_len = 50
    for _ in range(max_summary_len):
        # Decoder expects [target_seq, encoder_outputs, state_h, state_c]
        decoder_inputs = [target_seq]
        if encoder_outputs is not None:
            decoder_inputs.append(encoder_outputs)
        decoder_inputs.extend([state_h, state_c])
        output_tokens, h, c = decoder_model.predict(decoder_inputs)
        sampled_token_index = tf.argmax(output_tokens[0, -1, :]).numpy()
        if sampled_token_index == end_token:
            break
        sampled_word = None
        for word, index in summary_tokenizer.word_index.items():
            if index == sampled_token_index:
                sampled_word = word
                break

        # Stop conditions for the loop
        if sampled_word is None:
            break
        decoded_sentence.append(sampled_word)
        target_seq = tf.constant([[sampled_token_index]])
        state_h, state_c = h, c

    return ' '.join(decoded_sentence) if decoded_sentence else 'Summary could not be generated.'

@app.route('/api/summarize', methods=['POST'])
def handle_summarization():
    """API endpoint to handle text summarization requests."""
    # Check if the model was loaded successfully on startup
    if ml_model_status != "loaded":
        return jsonify({'error': f'ML models are not loaded. Server status: {ml_model_status}.'}), 500

    try:
        data = request.get_json()
        long_text = data.get('text')

        if not long_text:
            return jsonify({'error': 'No text provided.'}), 400

        # Call the summarization function with the user's text
        summary = summarize_text_with_model(long_text)
        return jsonify({'summary': summary})

    except Exception as e:
        print(f"API Error during summarization: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '_main_':
    print("Starting Flask server...")
    app.run(debug=True, port=5000)