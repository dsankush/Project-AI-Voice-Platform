"""
Provider APIs - Voices, Models, TTS/STT Providers
Complete API for fetching all OmniDimension providers, voices, and models
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from services.omnidim_service import omnidim_service
from utils.dependencies import get_current_user
from models.user import User
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/providers", tags=["Providers"])


@router.get("/voices")
async def get_voices(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=100),
    provider: Optional[str] = None,
    language: Optional[str] = None,
    gender: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """Get all available voices with filters"""
    try:
        print(f"📊 Fetching voices - page: {page}, page_size: {page_size}")
        
        # Call OmniDimension service
        result = omnidim_service.list_voices(page=page, page_size=page_size)
        
        print(f"📊 Result type: {type(result)}")
        print(f"📊 Result keys: {result.keys() if isinstance(result, dict) else 'Not a dict'}")
        
        # Extract voices
        voices = result.get('voices', []) if isinstance(result, dict) else []
        
        print(f"📊 Got {len(voices)} voices from OmniDimension")
        
        # Apply filters
        filtered_voices = list(voices)  # Create a copy
        
        if provider:
            print(f"🔍 Filtering by provider: {provider}")
            filtered_voices = [v for v in filtered_voices if v.get('service', '').lower() == provider.lower()]
            print(f"🔍 After provider filter: {len(filtered_voices)} voices")
        
        if language:
            print(f"🔍 Filtering by language: {language}")
            filtered_voices = [v for v in filtered_voices 
                             if any(language.lower() in str(tag).lower() for tag in v.get('tags', []))]
            print(f"🔍 After language filter: {len(filtered_voices)} voices")
        
        if gender:
            print(f"🔍 Filtering by gender: {gender}")
            filtered_voices = [v for v in filtered_voices 
                             if any(gender.lower() in str(tag).lower() for tag in v.get('tags', []))]
            print(f"🔍 After gender filter: {len(filtered_voices)} voices")
        
        if search:
            print(f"🔍 Filtering by search: {search}")
            search_lower = search.lower()
            filtered_voices = [v for v in filtered_voices 
                             if search_lower in v.get('name', '').lower() 
                             or search_lower in v.get('display_name', '').lower()
                             or any(search_lower in str(tag).lower() for tag in v.get('tags', []))]
            print(f"🔍 After search filter: {len(filtered_voices)} voices")
        
        print(f"✅ Returning {len(filtered_voices)} filtered voices")
        
        response_data = {
            'voices': filtered_voices,
            'total': len(filtered_voices),
            'page': page,
            'page_size': page_size
        }
        
        print(f"✅ Response ready with {len(response_data['voices'])} voices")
        
        return response_data
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"❌ ERROR in get_voices:")
        print(error_detail)
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/voices/{voice_id}")
async def get_voice_details(
    voice_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get detailed information about a specific voice"""
    try:
        voices_result = omnidim_service.list_voices(page=1, page_size=500)
        voices = voices_result.get('voices', [])
        voice = next((v for v in voices if v.get('id') == voice_id), None)
        
        if not voice:
            raise HTTPException(status_code=404, detail="Voice not found")
        
        return voice
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching voice details: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models")
async def get_models(current_user: User = Depends(get_current_user)):
    """Get all available LLM models"""
    try:
        logger.info("Fetching AI models")
        all_providers = omnidim_service.client.providers.list_all()
        llm_models = all_providers.get('services', {}).get('LLM', [])
        logger.info(f"Got {len(llm_models)} models")
        
        return {
            'models': llm_models,
            'total': len(llm_models)
        }
    except Exception as e:
        logger.error(f"Error fetching models: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tts")
async def get_tts_providers(current_user: User = Depends(get_current_user)):
    """Get all TTS providers"""
    try:
        logger.info("Fetching TTS providers")
        tts = omnidim_service.client.providers.list_tts()
        logger.info(f"Got {len(tts.get('tts', []))} TTS providers")
        return tts
    except Exception as e:
        logger.error(f"Error fetching TTS providers: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stt")
async def get_stt_providers(current_user: User = Depends(get_current_user)):
    """Get all STT providers"""
    try:
        logger.info("Fetching STT providers")
        stt = omnidim_service.client.providers.list_stt()
        logger.info(f"Got {len(stt.get('stt', []))} STT providers")
        return stt
    except Exception as e:
        logger.error(f"Error fetching STT providers: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/languages")
async def get_languages(current_user: User = Depends(get_current_user)):
    """Get all supported languages"""
    try:
        voices_result = omnidim_service.list_voices(page=1, page_size=500)
        voices = voices_result.get('voices', [])
        
        # Extract unique languages
        languages = set()
        for voice in voices:
            for tag in voice.get('tags', []):
                tag_str = str(tag).lower()
                if 'hindi' in tag_str or tag_str == 'hi':
                    languages.add(('hi', 'Hindi', 'हिंदी'))
                elif 'english' in tag_str or 'en' in tag_str:
                    languages.add(('en', 'English', 'English'))
                elif 'tamil' in tag_str or tag_str == 'ta':
                    languages.add(('ta', 'Tamil', 'தமிழ்'))
                elif 'marathi' in tag_str or tag_str == 'mr':
                    languages.add(('mr', 'Marathi', 'मराठी'))
                elif 'telugu' in tag_str or tag_str == 'te':
                    languages.add(('te', 'Telugu', 'తెలుగు'))
        
        return {
            'languages': [
                {'code': code, 'name': name, 'native_name': native}
                for code, name, native in sorted(languages)
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching languages: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/voice-preview")
async def voice_preview(
    voice_id: int,
    text: str = "Hello! This is a voice preview.",
    current_user: User = Depends(get_current_user)
):
    """Get audio preview URL for a voice"""
    try:
        voices_result = omnidim_service.list_voices(page=1, page_size=500)
        voices = voices_result.get('voices', [])
        voice = next((v for v in voices if v.get('id') == voice_id), None)
        
        if not voice:
            raise HTTPException(status_code=404, detail="Voice not found")
        
        if voice.get('sample_url') and voice['sample_url'] != False:
            return {
                'preview_url': voice['sample_url'],
                'voice_id': voice_id,
                'voice_name': voice.get('display_name'),
                'provider': voice.get('service')
            }
        else:
            return {
                'message': 'No preview available for this voice',
                'voice_id': voice_id
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting voice preview: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/all")
async def get_all_providers(current_user: User = Depends(get_current_user)):
    """Get all providers (LLM, TTS, STT) in one call"""
    try:
        return omnidim_service.client.providers.list_all()
    except Exception as e:
        logger.error(f"Error fetching all providers: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))