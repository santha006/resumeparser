"""
AI-Powered Resume Parser Service

Uses OpenRouter LLM API to intelligently extract and normalize resume data
from unstructured text input, PDFs, and images.
"""

import json
import logging
import base64
from openai import OpenAI
from django.conf import settings
from pypdf import PdfReader

logger = logging.getLogger(__name__)

# System prompt that instructs the LLM how to parse resumes
SYSTEM_PROMPT = """You are an expert resume parser AI. Your job is to extract structured information from raw, unstructured resume text or images.

The input may be messy. You must intelligently interpret the input regardless of format.

Extract the following fields and return ONLY valid JSON (no markdown, no explanation, no code fences):

{
  "name": "Full name of the person (properly capitalized). null if not found.",
  "education": "Highest qualification with field of study (e.g., 'BTech Computer Science', 'MBA Finance'). Normalize abbreviations (btech→BTech, mca→MCA, bsc→BSc). null if not found.",
  "location": "City and/or State (e.g., 'Chennai, Tamil Nadu'). Normalize city/state names to proper capitalization. null if not found.",
  "skills": ["List of technical skills, properly capitalized and normalized. Fix spelling mistakes (pythohn→Python, javascrpt→JavaScript). Remove duplicates. Return as sorted array."],
  "experience": {
    "years": "Number of years of experience as a string. '0' if not mentioned or fresher.",
    "experience_level": "One of: Fresher (0 years), Junior (1-2 years), Mid (3-5 years), Senior (6+ years)"
  }
}

Rules:
1. ALWAYS return valid JSON. Nothing else.
2. Fix common spelling mistakes in skills (e.g., pythohn→Python, djnago→Django, reactjs→React).
3. Normalize education abbreviations (btech→BTech, mtech→MTech, bsc→BSc, mba→MBA, phd→PhD).
4. For location, combine city and state if both are present (e.g., "chennai, tamil nadu" → "Chennai, Tamil Nadu").
5. Skills should be properly capitalized technology names (e.g., html→HTML, css→CSS, nodejs→Node.js).
6. If experience years are not explicitly mentioned, default to "0" and level to "Fresher".
7. Do NOT include soft skills or generic terms — only technical skills, tools, frameworks, and languages.
8. The name field should only contain the person's actual name, not education or location data.
"""


import os

def _get_client():
    """Create an OpenAI client for Groq."""
    
    # ⚠️ Use environment variables for API keys when pushing to GitHub ⚠️
    api_key = getattr(settings, 'GROQ_API_KEY', os.environ.get('GROQ_API_KEY', 'gsk_YOUR_GROQ_API_KEY_HERE'))
    
    return OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key,
    )


def _clean_json_response(text: str) -> str:
    """Clean LLM response to extract valid JSON."""
    text = text.strip()

    # Remove markdown code fences if present
    if text.startswith('```'):
        # Remove opening fence (```json or ```)
        first_newline = text.find('\n')
        if first_newline != -1:
            text = text[first_newline + 1:]
        # Remove closing fence
        if text.endswith('```'):
            text = text[:-3]
        text = text.strip()

    return text


def parse_resume_with_ai(raw_input: str, file_obj=None) -> dict:
    """
    Parse resume text or file using OpenRouter AI.
    """
    if not file_obj and (not raw_input or not raw_input.strip()):
        return {
            'name': None,
            'education': None,
            'location': None,
            'skills': [],
            'experience': {
                'years': '0',
                'experience_level': 'Fresher',
            }
        }

    response_text = ""

    try:
        client = _get_client()
        # Use Groq's high-speed, completely free model
        model_name = getattr(settings, 'AI_MODEL', 'llama-3.3-70b-versatile')

        prompt_text = "Parse this resume and extract structured data:\n\n"
        if raw_input and raw_input.strip():
            prompt_text += raw_input.strip() + "\n\n"

        content = []

        if file_obj:
            mime_type = file_obj.content_type
            
            # If it's a PDF, extract text directly using PyPDF to save tokens and improve compatibility
            if file_obj.name.lower().endswith('.pdf') or 'pdf' in mime_type.lower():
                try:
                    pdf = PdfReader(file_obj)
                    extracted_text = "\\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])
                    prompt_text += f"\n[Extracted PDF Content]:\n{extracted_text}"
                except Exception as ex:
                    logger.warning(f"PyPDF failed to parse: {ex}")
                    prompt_text += "\n[Attached file is an unreadable PDF]"
                    
                content.append({
                    "type": "text",
                    "text": prompt_text
                })
                
            # If it's an image, Groq currently does not support vision natively on this tier.
            elif file_obj.name.lower().endswith(('.png', '.jpg', '.jpeg')) or 'image' in mime_type.lower():
                return {
                    'name': None, 'education': None, 'location': None, 'skills': [],
                    'experience': {'years': '0', 'experience_level': 'Fresher'},
                    '_error': 'Image parsing is not currently supported on Groq free tier. Please upload a PDF or paste text instead.',
                }
            else:
                content.append({"type": "text", "text": prompt_text + "\n[Unsupported file type attached]" })
        else:
            content.append({
                "type": "text",
                "text": prompt_text
            })

        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": content}
            ],
            temperature=0.1,
            max_tokens=1024,
            response_format={"type": "json_object"}
        )

        response_text = response.choices[0].message.content
        cleaned_json = _clean_json_response(response_text)

        logger.info(f"AI raw response: {response_text}")

        parsed = json.loads(cleaned_json)

        # Validate and normalize
        result = {
            'name': parsed.get('name') or None,
            'education': parsed.get('education') or None,
            'location': parsed.get('location') or None,
            'skills': parsed.get('skills', []) or [],
            'experience': {
                'years': str(parsed.get('experience', {}).get('years', '0') or '0'),
                'experience_level': parsed.get('experience', {}).get(
                    'experience_level', 'Fresher'
                ) or 'Fresher',
            }
        }

        if isinstance(result['skills'], list):
            result['skills'] = [str(s) for s in result['skills'] if s]
            result['skills'] = sorted(set(result['skills']))
        else:
            result['skills'] = []

        valid_levels = {'Fresher', 'Junior', 'Mid', 'Senior'}
        if result['experience']['experience_level'] not in valid_levels:
            result['experience']['experience_level'] = 'Fresher'

        return result

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse AI response as JSON: {e}")
        return {
            'name': None, 'education': None, 'location': None, 'skills': [],
            'experience': {'years': '0', 'experience_level': 'Fresher'},
            '_error': 'AI returned invalid JSON. Please try again.',
        }

    except Exception as e:
        logger.error(f"AI API error: {e}")
        return {
            'name': None, 'education': None, 'location': None, 'skills': [],
            'experience': {'years': '0', 'experience_level': 'Fresher'},
            '_error': f'AI service error: {str(e)}',
        }
