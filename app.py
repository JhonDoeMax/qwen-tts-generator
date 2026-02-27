import streamlit as st
import requests
import io
import json
import base64

st.set_page_config(page_title="TTS Generator", page_icon="🔊")

st.title("🔊 TTS Generator")

with st.form("tts_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        text = st.text_area("Text to synthesize", height=100, placeholder="Enter text here...")
        task_type = st.selectbox("Task Type", ["CustomVoice", "VoiceDesign", "Base"], index=0)
        language = st.selectbox("Language", ["Auto", "chinese", "english", "japanese", "korean", "french", "german", "spanish", "russian"], index=0)
        output_format = st.selectbox("Output Format", ["opus", "wav", "flac", "ogg", "mp3"], index=0)
        speaker = st.selectbox("Speaker", ["Vivian", "Serena", "Uncle_Fu", "Dylan", "Eric", "Ryan", "Aiden", "Ono_Anna", "Sohee"], index=0)
        instruct = st.text_area("Instruction", value="")
        stream = st.checkbox("Enable streaming", value=False)
    
    with col2:
        do_sample = st.checkbox("Do Sample", value=True)
        top_k = st.number_input("Top K", value=50, min_value=0)
        top_p = st.number_input("Top P", value=1.0, min_value=0.0, max_value=1.0, step=0.1)
        temperature = st.number_input("Temperature", value=0.9, min_value=0.0, max_value=2.0, step=0.1)
        repetition_penalty = st.number_input("Repetition Penalty", value=1.05, min_value=0.0, step=0.05)
        max_new_tokens = st.number_input("Max New Tokens", value=2048, min_value=1)
        seed = st.number_input("Seed", value=None, min_value=0)
        timestamps = st.checkbox("Timestamps", value=False)
    
    with st.expander("Advanced Streaming Options"):
        stream_chunk_tokens = st.number_input("Stream Chunk Tokens", value=24, min_value=1)
        stream_left_context_tokens = st.number_input("Stream Left Context Tokens", value=25, min_value=0)
    
    with st.expander("Subtalker Options"):
        subtalker_dosample = st.checkbox("Subtalker Do Sample", value=True)
        subtalker_top_k = st.number_input("Subtalker Top K", value=50, min_value=0)
        subtalker_top_p = st.number_input("Subtalker Top P", value=1.0, min_value=0.0, max_value=1.0)
        subtalker_temperature = st.number_input("Subtalker Temperature", value=0.9, min_value=0.0)

    with st.expander("Base Task Options (for Base task_type)"):
        ref_audio = st.text_input("Reference Audio URL")
        ref_text = st.text_area("Reference Text")
        x_vector_only_mode = st.checkbox("X-Vector Only Mode", value=False)
    
    submit = st.form_submit_button("Generate Speech", type="primary")

if submit:
    if not text:
        st.error("Please enter text to synthesize")
    else:
        payload = {
            "text": text,
            "stream": stream,
            "task_type": task_type,
            "language": language,
            "output_format": output_format,
            "speaker": speaker,
            "instruct": instruct,
            "do_sample": do_sample,
            "top_k": top_k,
            "top_p": top_p,
            "temperature": temperature,
            "repetition_penalty": repetition_penalty,
            "max_new_tokens": max_new_tokens,
            "seed": seed if seed else None,
            "timestamps": timestamps,
            "stream_chunk_tokens": stream_chunk_tokens,
            "stream_left_context_tokens": stream_left_context_tokens,
            "subtalker_dosample": subtalker_dosample,
            "subtalker_top_k": subtalker_top_k,
            "subtalker_top_p": subtalker_top_p,
            "subtalker_temperature": subtalker_temperature,
        }
        
        if task_type == "Base":
            if not ref_audio:
                st.error("Reference audio is required for Base task type")
            else:
                payload["ref_audio"] = ref_audio
                payload["ref_text"] = ref_text
                payload["x_vector_only_mode"] = x_vector_only_mode
        
        with st.spinner("Generating speech..."):
            try:
                if stream:
                    full_audio = b""
                    audio_placeholder = st.empty()
                    status_placeholder = st.empty()
                    audio_format_val = "opus"
                    sample_rate = 24000
                    
                    with requests.post(
                        "http://localhost:8188/tts/generate",
                        json=payload,
                        stream=True,
                        timeout=120
                    ) as response:
                        if response.status_code == 200:
                            for line in response.iter_lines():
                                if line:
                                    line = line.decode('utf-8')
                                    try:
                                        data = json.loads(line)
                                        audio_key = None
                                        if "audio_base64" in data:
                                            audio_key = "audio_base64"
                                        elif "audio_bytes" in data:
                                            audio_key = "audio_bytes"
                                        elif "audio_data" in data:
                                            audio_key = "audio_data"
                                        
                                        if audio_key:
                                            chunk = base64.b64decode(data[audio_key])
                                            full_audio += chunk
                                            
                                            if data.get("audio_format") == "pcm_s16le":
                                                import wave
                                                wav_buffer = io.BytesIO()
                                                with wave.open(wav_buffer, 'wb') as wav_file:
                                                    wav_file.setnchannels(1)
                                                    wav_file.setsampwidth(2)
                                                    wav_file.setframerate(data.get("sample_rate", 24000))
                                                    wav_file.writeframes(full_audio)
                                                wav_buffer.seek(0)
                                                audio_placeholder.audio(wav_buffer.read(), format="audio/wav")
                                            else:
                                                audio_placeholder.audio(full_audio, format="audio/ogg")
                                            
                                            status_placeholder.info(f"Duration: {data.get('duration_seconds', 0):.2f}s")
                                        elif "text" in data:
                                            status_placeholder.info(f"Processing: {data.get('text', '')}")
                                    except json.JSONDecodeError:
                                        continue
                            
                            if full_audio:
                                st.success(f"Streaming complete! Duration: {len(full_audio)/6000:.2f}s")
                            else:
                                st.warning("No audio data received")
                        else:
                            st.error(f"Error: {response.status_code}")
                else:
                    response = requests.post(
                        "http://localhost:8188/tts/generate",
                        json=payload,
                        timeout=120
                    )
                    
                    if response.status_code == 200:
                        content_type = response.headers.get("Content-Type", "")
                        
                        if "audio" in content_type:
                            st.audio(response.content, format=f"audio/{output_format}")
                            st.success("Audio generated successfully!")
                        elif "json" in content_type or "ndjson" in content_type:
                            data = response.json()
                            
                            if "audio_data" in data or "audio_bytes" in data:
                                audio_key = "audio_bytes" if "audio_bytes" in data else "audio_data"
                                audio_bytes = base64.b64decode(data[audio_key])
                                audio_format_val = data.get("audio_format", output_format)
                                
                                if audio_format_val == "pcm_s16le":
                                    import wave
                                    import numpy as np
                                    sample_rate = data.get("sample_rate", 24000)
                                    num_samples = data.get("num_samples", len(audio_bytes) // 2)
                                    wav_buffer = io.BytesIO()
                                    with wave.open(wav_buffer, 'wb') as wav_file:
                                        wav_file.setnchannels(1)
                                        wav_file.setsampwidth(2)
                                        wav_file.setframerate(sample_rate)
                                        wav_file.writeframes(audio_bytes)
                                    wav_buffer.seek(0)
                                    st.audio(wav_buffer.read(), format="audio/wav")
                                else:
                                    format_map = {
                                        "opus": "audio/ogg",
                                        "wav": "audio/wav",
                                        "flac": "audio/flac",
                                        "ogg": "audio/ogg",
                                        "mp3": "audio/mp3"
                                    }
                                    audio_format = format_map.get(audio_format_val, f"audio/{output_format}")
                                    st.audio(audio_bytes, format=audio_format)
                                st.success(f"Audio generated! Duration: {data.get('duration_seconds', 'N/A')}s")
                            else:
                                st.json(data)
                        else:
                            st.write(response.content)
                    else:
                        st.error(f"Error: {response.status_code}")
                        st.text(response.text)
                    
            except requests.exceptions.ConnectionError:
                st.error("Could not connect to TTS service. Make sure it's running at http://localhost:8188")
            except Exception as e:
                st.error(f"Error: {str(e)}")
