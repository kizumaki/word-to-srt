import streamlit as st
from docx import Document
import re
import io
import os

def process_docx_to_srt(uploaded_file):
    """
    Reads a Word document (.docx), detects the subtitle structure, 
    and converts it into standard SRT format.
    """
    # 1. Read the Word file
    document = Document(uploaded_file)
    
    # Extract text from all paragraphs and strip leading/trailing whitespaces
    lines = [p.text.strip() for p in document.paragraphs]
    
    # Remove completely empty lines to normalize input data
    lines = [line for line in lines if line != ""]
    
    srt_content = ""
    
    # Regex pattern to match Timecode line
    # (e.g., 00:00:10,700 --> 00:00:11,200 or 00:00:34.764 --> 00:00:37.897)
    timecode_pattern = re.compile(r'\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}')
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # BLOCK DETECTION LOGIC:
        # Check if the current line is a numeric string (Index)
        # AND the immediately following line matches the Timecode format
        if line.isdigit() and i + 1 < len(lines) and timecode_pattern.search(lines[i+1]):
            
            # If not the first subtitle block, add a double newline (\n\n) 
            # to create a separation gap between entries (SRT standard)
            if srt_content != "":
                srt_content += "\n\n"
                
            # Write Index
            srt_content += line + "\n"
            
            # Write Timecode
            srt_content += lines[i+1] + "\n"
            
            i += 2 # Move past the 2 processed lines
            
            # Write Subtitle Content (supports single or multi-line entries)
            while i < len(lines):
                # Look-ahead: Check if current and next line mark 
                # the start of a NEW subtitle block
                if lines[i].isdigit() and i + 1 < len(lines) and timecode_pattern.search(lines[i+1]):
                    break # Exit inner loop so the outer loop can handle the new block
                else:
                    # Append subtitle text line
                    srt_content += lines[i] + "\n"
                    i += 1
        else:
            # Skip any unformatted text / extra lines
            i += 1
            
    # Strip trailing whitespace and encode as UTF-8 bytes
    srt_bytes = srt_content.strip().encode('utf-8')
    
    # Save to memory buffer
    modified_file = io.BytesIO(srt_bytes)
    return modified_file

# --- STREAMLIT UI ---
st.set_page_config(page_title="DOCX to SRT Converter", layout="wide")

st.markdown("## 🔄 Word (.docx) to SRT Subtitle Converter")
st.markdown("This tool extracts subtitle scripts from a Word document and converts them into a standard **.srt** format. It automatically handles multi-line entries and cleans up formatting gaps.")
st.markdown("---")

uploaded_file = st.file_uploader(
    "1. Upload your Word (.docx) subtitle script",
    type=['docx'],
    help="Only .docx files are accepted."
)

if uploaded_file is not None:
    # Extract original filename
    original_filename = uploaded_file.name
    file_name_without_ext = os.path.splitext(original_filename)[0]
    
    st.info(f"File uploaded successfully: **{original_filename}**")
    
    if st.button("2. CONVERT TO SRT"):
        with st.spinner('Parsing document and generating SRT file...'):
            try:
                # Process file
                modified_file_io = process_docx_to_srt(uploaded_file)
                
                new_filename = f"CONVERTED_{file_name_without_ext}.srt"

                st.success("✅ Conversion complete! Your SRT file is ready for download.")
                
                # Download button
                st.download_button(
                    label="3. Download Converted SRT File",
                    data=modified_file_io,
                    file_name=new_filename,
                    mime="text/plain"
                )
                
                st.markdown("---")
                st.balloons()

            except Exception as e:
                st.error(f"An error occurred during processing: {e}")
                st.warning("Please ensure your Word document strictly follows the block pattern: [Index] -> [Timecode] -> [Subtitle Text].")