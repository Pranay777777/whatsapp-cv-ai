from twilio.rest import Client
from twilio.request_validator import RequestValidator
from fastapi import Request, HTTPException
import urllib.parse
from typing import Dict, Any, Optional
from app.config.settings import get_settings
import logging

logger = logging.getLogger(__name__)

class TwilioService:
    def __init__(self):
        settings = get_settings()
        self.client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        self.validator = RequestValidator(settings.TWILIO_AUTH_TOKEN)
        self.whatsapp_number = settings.TWILIO_WHATSAPP_NUMBER
        logger.info("Twilio service initialized")
    
    def validate_request(self, request: Request, form_data: Dict[str, Any]) -> bool:
        """Validate Twilio webhook request signature"""
        try:
            settings = get_settings()
            if not settings.TWILIO_WEBHOOK_SECRET:
                logger.warning("Twilio webhook secret not set, skipping validation")
                return True
            
            # Get the signature from headers
            signature = request.headers.get('X-Twilio-Signature', '')
            
            # Build the URL for validation
            url = str(request.url)
            
            # Validate the request
            is_valid = self.validator.validate(
                url=url,
                params=form_data,
                signature=signature
            )
            
            if not is_valid:
                logger.warning("Invalid Twilio signature received")
            
            return is_valid
            
        except Exception as e:
            logger.error(f"Twilio validation error: {str(e)}")
            return False
    
    def send_whatsapp_message(self, to_number: str, message: str) -> bool:
        """Send WhatsApp message via Twilio"""
        try:
            message = self.client.messages.create(
                body=message,
                from_=self.whatsapp_number,
                to=f"whatsapp:{to_number}"
            )
            logger.info(f"WhatsApp message sent to {to_number}: {message.sid}")
            return True
        except Exception as e:
            logger.error(f"Failed to send WhatsApp message: {str(e)}")
            return False
    
    def parse_incoming_message(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse incoming WhatsApp message data"""
        try:
            message_sid = form_data.get('MessageSid', '')
            from_number = form_data.get('From', '').replace('whatsapp:', '')
            message_body = form_data.get('Body', '')
            media_url = form_data.get('MediaUrl0', '')
            media_content_type = form_data.get('MediaContentType0', '')
            num_media = int(form_data.get('NumMedia', 0))
            
            parsed_data = {
                'message_sid': message_sid,
                'from_number': from_number,
                'message_body': message_body,
                'has_media': num_media > 0,
                'media_url': media_url if num_media > 0 else None,
                'media_content_type': media_content_type if num_media > 0 else None,
                'num_media': num_media
            }
            
            logger.info(f"Parsed incoming message from {from_number}: {len(message_body)} chars, {num_media} media files")
            return parsed_data
            
        except Exception as e:
            logger.error(f"Error parsing incoming message: {str(e)}")
            raise HTTPException(status_code=400, detail="Invalid message format")
    
    def download_media(self, media_url: str) -> Optional[bytes]:
        """Download media file from Twilio URL"""
        try:
            # Twilio media URLs require authentication
            response = self.client.request('GET', media_url)
            if response.status_code == 200:
                logger.info(f"Successfully downloaded media from {media_url}")
                return response.content
            else:
                logger.error(f"Failed to download media: HTTP {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error downloading media: {str(e)}")
            return None
    
    def send_welcome_message(self, to_number: str) -> bool:
        """Send welcome message to new users"""
        welcome_message = """
🤖 *Welcome to CV AI Assistant!*

I can help you process resumes and CVs. Here's what I can do:

📄 *Send a CV/Resume*: Upload a PDF, DOCX, or image file
📝 *Paste Text*: Send the resume text directly
ℹ️ *Help*: Show this message again

I'll extract the candidate information and store it securely.

*Supported formats*: PDF, Word documents, Images (JPEG, PNG), Text
        """
        return self.send_whatsapp_message(to_number, welcome_message)
    
    def send_processing_message(self, to_number: str, filename: str) -> bool:
        """Send message indicating processing has started"""
        message = f"🔄 Processing your file: {filename}\n\nI'm extracting candidate information. This may take a moment..."
        return self.send_whatsapp_message(to_number, message)
    
    def send_success_message(self, to_number: str, candidate_name: str, confidence: float) -> bool:
        """Send success message after processing"""
        message = f"""
✅ *Successfully processed resume!*

*Candidate*: {candidate_name or 'Not specified'}
*Confidence*: {confidence}%

The candidate information has been stored in our database. You can search for this candidate later.
        """
        return self.send_whatsapp_message(to_number, message)
    
    def send_error_message(self, to_number: str, error: str) -> bool:
        """Send error message to user"""
        message = f"""
❌ *Processing Failed*

Error: {error}

Please make sure you've sent a valid resume file (PDF, DOCX) or text, and try again.
        """
        return self.send_whatsapp_message(to_number, message)