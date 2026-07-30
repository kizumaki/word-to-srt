import streamlit as st
from docx import Document
import re
import io
import os
import zipfile

def process_docx_to_srt(uploaded_file):
    """
    Reads a Word document (.docx), detects the subtitle structure, 
    and converts it into standard SRT format.
    """
    document = Document(uploaded_file)
    
    # Extract text and remove empty spaces at ends
    lines = [p.text.strip() for p in document.paragraphs]
    lines = [line for line in lines if line != ""]
    
    srt_content = ""
    timecode_pattern = re.compile(r'\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}')
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Check if line is Index and next line is Timecode
        if line.isdigit() and i + 1 < len(lines) and timecode_pattern.search(lines[i+1]):
            
            # Add exactly ONE newline between subtitle blocks
            # (Because the previous subtitle line already ends with a newline)
            if srt_content != "":
                srt_content += "\n"
                
            # Write Index and Timecode
            srt_content += line + "\n"
            srt_content += lines[i+1] + "\n"
            
            i += 2 
            
            # Write Subtitle Content
            while i < len(lines):
                if lines[i].isdigit() and i + 1 < len(lines) and timecode_pattern.search(lines[i+1]):
                    break 
                else:
                    srt_content += lines[i] + "\n"
                    i += 1
        else:
            i += 1
            
    # Return as UTF-8 encoded bytes
    return srt_content.strip().encode('utf-8')

# --- STREAMLIT UI ---
st.set_page_config(page_title="DOCX to SRT Batch Converter", layout="wide")

st.markdown("## 🔄 Batch Word (.docx) to SRT Converter")
st.markdown("Extract subtitle scripts from Word documents and convert them into standard **.srt** format. You can upload a single file or **thousands of files** at once for batch processing.")
st.markdown("---")

# Enable multiple file uploads
uploaded_files = st.file_uploader(
    "1. Upload your Word (.docx) subtitle scripts",
    type=['docx'],
    accept_multiple_files=True,
    help="Select one or multiple .docx files. Hold Ctrl/Cmd to select multiple, or drag and drop."
)

if uploaded_files:
    st.info(f"{len(uploaded_files)} file(s) selected ready for conversion.")
    
    if st.button("2. CONVERT TO SRT"):
        with st.spinner('Processing files... Please wait!'):
            try:
                # If only 1 file is uploaded -> Download as a single .srt file
                if len(uploaded_files) == 1:
                    file = uploaded_files[0]
                    file_name_without_ext = os.path.splitext(file.name)[0]
                    
                    srt_bytes = process_docx_to_srt(file)
                    new_filename = f"{file_name_without_ext}.srt" # Keeps exact original name

                    st.success("✅ Conversion complete!")
                    st.download_button(
                        label=f"3. Download {new_filename}",
                        data=srt_bytes,
                        file_name=new_filename,
                        mime="text/plain"
                    )
                
                # If multiple files are uploaded -> Compress into a .zip file
                else:
                    zip_buffer = io.BytesIO()
                    error_files = []
                    success_count = 0
                    
                    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                        for file in uploaded_files:
                            try:
                                file_name_without_ext = os.path.splitext(file.name)[0]
                                srt_bytes = process_docx_to_srt(file)
                                new_filename = f"{file_name_without_ext}.srt"
                                
                                # Add the converted srt to the zip file
                                zip_file.writestr(new_filename, srt_bytes)
                                success_count += 1
                            except Exception as e:
                                error_files.append(file.name)
                                
                    if success_count > 0:
                        st.success(f"✅ Successfully converted {success_count} file(s)!")
                        st.download_button(
                            label=f"3. Download All Files (.ZIP)",
                            data=zip_buffer.getvalue(),
                            file_name="Converted_SRT_Files.zip",
                            mime="application/zip"
                        )
                        
                    if error_files:
                        st.error(f"❌ Failed to convert {len(error_files)} file(s): {', '.join(error_files)}")
                        st.warning("Please check if these failed files follow the correct [Index -> Timecode -> Text] pattern.")

                st.markdown("---")
                st.balloons()

            except Exception as e:
                st.error(f"A critical error occurred: {e}")
