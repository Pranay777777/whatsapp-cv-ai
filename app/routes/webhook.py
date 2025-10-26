from fastapi import APIRouter, Request, Depends, HTTPException, BackgroundTasks
from fastapi.responses import Response
from sqlalchemy.orm import Session
import httpx
import logging
from typing import Dict, Any

from app.core.database import get_db
from app.services.twilio_service import TwilioService
from app.services.ai_parser import AIParser
from app.services.database_service import DatabaseService
from app.utils.file_processor import FileProcessor
from app.schemas.candidate import CandidateCreate, WebhookResponse

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/whatsapp", response_model=WebhookResponse)
async def whatsapp_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Webhook endpoint for receiving WhatsApp messages via Twilio
    """
    try:
        # Parse form data
        form_data = await request.form()
        form_dict = dict(form_data)
        
        # Initialize services
        twilio_service = TwilioService()
        ai_parser = AIParser()
        
        # Validate Twilio request (optional but recommended for production)
        if not twilio_service.validate_request(request, form_dict):
            logger.warning("Twilio signature validation failed")
            # We can choose to proceed anyway for development
        
        # Parse incoming message
        message_data = twilio_service.parse_incoming_message(form_dict)
        from_number = message_data['from_number']
        message_body = message_data['message_body']
        
        logger.info(f"Received message from {from_number}: {message_body}")
        
        # Handle different message types
        if message_data['has_media']:
            # Process media file (resume/CV)
            return await _handle_media_message(
                message_data, from_number, twilio_service, 
                ai_parser, db, background_tasks
            )
        elif message_body.strip().lower() in ['hello', 'hi', 'help', 'start']:
            # Send welcome message
            twilio_service.send_welcome_message(from_number)
            return WebhookResponse(
                success=True,
                message="Welcome message sent"
            )
        elif message_body.strip():
            # Process text message as resume
            return await _handle_text_message(
                message_body, from_number, twilio_service,
                ai_parser, db, background_tasks
            )
        else:
            # Empty message
            twilio_service.send_welcome_message(from_number)
            return WebhookResponse(
                success=True,
                message="Welcome message sent for empty message"
            )
            
    except Exception as e:
        logger.error(f"Webhook processing error: {str(e)}")
        return WebhookResponse(
            success=False,
            message="Error processing webhook",
            error=str(e)
        )

async def _handle_media_message(
    message_data: Dict[str, Any],
    from_number: str,
    twilio_service: TwilioService,
    ai_parser: AIParser,
    db: Session,
    background_tasks: BackgroundTasks
) -> WebhookResponse:
    """Handle media file (resume) messages"""
    try:
        media_url = message_data['media_url']
        media_type = message_data['media_content_type']
        filename = f"resume_{from_number}.{FileProcessor.get_file_extension(media_type)}"
        
        # Send processing message
        twilio_service.send_processing_message(from_number, filename)
        
        # Download media file
        file_content = twilio_service.download_media(media_url)
        if not file_content:
            twilio_service.send_error_message(from_number, "Failed to download file")
            return WebhookResponse(
                success=False,
                message="Failed to download media file"
            )
        
        # Process in background
        background_tasks.add_task(
            _process_resume_file,
            file_content, filename, from_number,
            twilio_service, ai_parser, db
        )
        
        return WebhookResponse(
            success=True,
            message="Media file received and processing started"
        )
        
    except Exception as e:
        logger.error(f"Media message handling error: {str(e)}")
        twilio_service.send_error_message(from_number, str(e))
        return WebhookResponse(
            success=False,
            message="Error processing media file",
            error=str(e)
        )

async def _handle_text_message(
    message_body: str,
    from_number: str,
    twilio_service: TwilioService,
    ai_parser: AIParser,
    db: Session,
    background_tasks: BackgroundTasks
) -> WebhookResponse:
    """Handle text message as resume content"""
    try:
        # Send processing message
        twilio_service.send_processing_message(from_number, "text_resume")
        
        # Process in background
        background_tasks.add_task(
            _process_resume_text,
            message_body, from_number,
            twilio_service, ai_parser, db
        )
        
        return WebhookResponse(
            success=True,
            message="Text resume received and processing started"
        )
        
    except Exception as e:
        logger.error(f"Text message handling error: {str(e)}")
        twilio_service.send_error_message(from_number, str(e))
        return WebhookResponse(
            success=False,
            message="Error processing text resume",
            error=str(e)
        )

def _process_resume_file(
    file_content: bytes,
    filename: str,
    from_number: str,
    twilio_service: TwilioService,
    ai_parser: AIParser,
    db: Session
):
    """Background task to process resume file"""
    try:
        # Extract text from file
        file_processor = FileProcessor()
        extracted_text, file_type = file_processor.extract_text_from_file(file_content, filename)
        
        # Parse with AI
        ai_result = ai_parser.extract_candidate_info(extracted_text)
        
        # Handle AI parsing result
        _handle_ai_result(ai_result, from_number, twilio_service, db, filename, file_type)
        
    except Exception as e:
        logger.error(f"Resume file processing error: {str(e)}")
        twilio_service.send_error_message(from_number, str(e))

def _process_resume_text(
    text: str,
    from_number: str,
    twilio_service: TwilioService,
    ai_parser: AIParser,
    db: Session
):
    """Background task to process resume text"""
    try:
        # Parse with AI
        ai_result = ai_parser.extract_candidate_info(text)
        
        # Handle AI parsing result
        _handle_ai_result(ai_result, from_number, twilio_service, db, "text_input", "text")
        
    except Exception as e:
        logger.error(f"Resume text processing error: {str(e)}")
        twilio_service.send_error_message(from_number, str(e))

def _handle_ai_result(
    ai_result: Dict[str, Any],
    from_number: str,
    twilio_service: TwilioService,
    db: Session,
    filename: str,
    file_type: str
):
    """Handle AI parsing result and save to database"""
    try:
        if ai_result['success'] and ai_result['data']:
            candidate_data = ai_result['data']
            confidence = ai_result['confidence']
            
            # Create candidate in database
            candidate_create = CandidateCreate(
                **candidate_data,
                source_type="whatsapp",
                original_filename=filename,
                file_type=file_type,
                parsing_confidence=confidence,
                ai_model_used="gemini-1.5-flash",
                requires_manual_review=confidence < 70.0
            )
            
            # Check if candidate already exists
            if not DatabaseService.candidate_exists(db, candidate_data.get('email')):
                candidate = DatabaseService.create_candidate(db, candidate_create)
                
                # Create parsing log
                log_data = {
                    "candidate_id": candidate.id,
                    "original_text": str(candidate_data)[:1000],  # Truncate for storage
                    "file_name": filename,
                    "file_type": file_type,
                    "ai_model_used": "gemini-1.5-flash",
                    "raw_ai_response": ai_result.get('raw_response', '')[:2000],
                    "parsing_confidence": int(confidence),
                    "status": "success"
                }
                DatabaseService.create_parsing_log(db, log_data)
                
                # Send success message
                candidate_name = candidate_data.get('full_name', 'Unknown')
                twilio_service.send_success_message(from_number, candidate_name, confidence)
                
                logger.info(f"Successfully processed resume for {candidate_name} (confidence: {confidence}%)")
            else:
                twilio_service.send_whatsapp_message(
                    from_number, 
                    "⚠️ This candidate already exists in our database."
                )
        else:
            # AI parsing failed
            error_msg = ai_result.get('error', 'Unknown AI parsing error')
            twilio_service.send_error_message(from_number, error_msg)
            
            # Log the failure
            log_data = {
                "original_text": f"File: {filename}",
                "file_name": filename,
                "file_type": file_type,
                "ai_model_used": "gemini-1.5-flash",
                "raw_ai_response": ai_result.get('raw_response', '')[:2000],
                "parsing_confidence": 0,
                "status": "failed",
                "error_message": error_msg
            }
            DatabaseService.create_parsing_log(db, log_data)
            
    except Exception as e:
        logger.error(f"Error handling AI result: {str(e)}")
        twilio_service.send_error_message(from_number, f"Database error: {str(e)}")

@router.get("/test")
async def test_webhook():
    """Test endpoint to verify webhook is working"""
    return {"status": "webhook_active", "message": "WhatsApp webhook is running"}