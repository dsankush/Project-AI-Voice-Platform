"""
OmniDimension SDK wrapper service
Centralizes all OmniDimension API calls
"""
from omnidimension import Client, APIError
from utils.config import settings
from typing import Optional, Dict, List
import logging

logger = logging.getLogger(__name__)


class OmniDimensionService:
    """
    Wrapper class for OmniDimension SDK
    """
    
    def __init__(self):
        """Initialize OmniDimension client"""
        self.client = Client(
            api_key=settings.OMNIDIM_API_KEY,
            base_url=settings.OMNIDIM_BASE_URL
        )
    
    # ========================================================================
    # AGENT METHODS
    # ========================================================================
    
    def list_agents(self, page: int = 1, page_size: int = 30) -> Dict:
        """List all agents"""
        try:
            return self.client.agent.list(page=page, page_size=page_size)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def get_agent(self, agent_id: str) -> Dict:
        """Get agent details"""
        try:
            return self.client.agent.get(agent_id)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise

    def create_agent(self, agent_data: Dict) -> Dict:
        """
        Create a new agent in OmniDimension
        """
        try:
            # Required parameters
            name = agent_data.get("name")
            context_breakdown = agent_data.get("context_breakdown", [
                {
                    "title": "System Instructions",
                    "body": "You are a helpful AI assistant."
                }
            ])
            
            # Build kwargs for optional parameters
            kwargs = {}
            
            # Add welcome_message if provided
            if agent_data.get("welcome_message"):
                kwargs["welcome_message"] = agent_data["welcome_message"]
            
            # Add voice if provided - just send the voice_id string
            if agent_data.get("voice"):
                voice = agent_data["voice"]
                if isinstance(voice, dict):
                    kwargs["voice"] = voice.get("voice_id")
                else:
                    kwargs["voice"] = voice
            
            # Add model if provided
            if agent_data.get("model"):
                kwargs["model"] = agent_data["model"]
            
            # Add language if provided
            if agent_data.get("language"):
                kwargs["language"] = agent_data["language"]
            
            print(f"📤 Creating agent in OmniDimension:")
            print(f"   Name: {name}")
            print(f"   Context breakdown: {context_breakdown}")
            print(f"   Kwargs: {kwargs}")
            
            # Call the SDK's create method
            result = self.client.agent.create(
                name=name,
                context_breakdown=context_breakdown,
                **kwargs
            )
            
            print(f"✅ OmniDimension response: {result}")
            
            return result
            
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error creating agent: {e}")
            raise
    
    def update_agent(self, agent_id: str, data: Dict) -> Dict:
        """Update an agent"""
        try:
            return self.client.agent.update(agent_id, data)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def delete_agent(self, agent_id: str) -> Dict:
        """Delete an agent"""
        try:
            return self.client.agent.delete(agent_id)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    # ========================================================================
    # CALL METHODS
    # ========================================================================
    
    def dispatch_call(
        self,
        agent_id: int,
        to_number: str,
        from_number_id: Optional[int] = None,
        call_context: Optional[Dict] = None
    ) -> Dict:
        """Dispatch a call"""
        try:
            return self.client.call.dispatch_call(
                agent_id=agent_id,
                to_number=to_number,
                from_number_id=from_number_id,
                call_context=call_context or {}
            )
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def get_call_logs(
        self,
        page: int = 1,
        page_size: int = 30,
        agent_id: Optional[int] = None,
        call_status: Optional[str] = None
    ) -> Dict:
        """Get call logs"""
        try:
            return self.client.call.get_call_logs(
                page=page,
                page_size=page_size,
                agent_id=agent_id,
                call_status=call_status
            )
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def get_call_log(self, call_log_id: str) -> Dict:
        """Get specific call log"""
        try:
            return self.client.call.get_call_log(call_log_id)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    # ========================================================================
    # BULK CALL METHODS
    # ========================================================================
    
    def create_bulk_calls(
        self,
        name: str,
        contact_list: List[Dict],
        phone_number_id: int,
        agent_id: Optional[int] = None,
        **kwargs
    ) -> Dict:
        """Create bulk call campaign"""
        try:
            return self.client.bulk_call.create_bulk_calls(
                name=name,
                contact_list=contact_list,
                phone_number_id=phone_number_id,
                agent_id=agent_id,
                **kwargs
            )
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def fetch_bulk_calls(
        self,
        page: int = 1,
        page_size: int = 10,
        status: Optional[str] = None
    ) -> Dict:
        """Fetch bulk call campaigns"""
        try:
            return self.client.bulk_call.fetch_bulk_calls(
                page=page,
                page_size=page_size,
                status=status
            )
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def detail_bulk_calls(self, bulk_call_id: int) -> Dict:
        """Get bulk call details"""
        try:
            return self.client.bulk_call.detail_bulk_calls(bulk_call_id)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def bulk_calls_actions(
        self,
        bulk_call_id: int,
        action: str,
        **kwargs
    ) -> Dict:
        """Perform action on bulk call"""
        try:
            return self.client.bulk_call.bulk_calls_actions(
                bulk_call_id=bulk_call_id,
                action=action,
                **kwargs
            )
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def cancel_bulk_calls(self, bulk_call_id: int) -> Dict:
        """Cancel bulk call campaign"""
        try:
            return self.client.bulk_call.cancel_bulk_calls(bulk_call_id)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    # ========================================================================
    # PROVIDER METHODS
    # ========================================================================
    
    def list_llms(self) -> Dict:
        """List LLM providers"""
        try:
            return self.client.providers.list_llms()
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def list_voices(self, page: int = 1, page_size: int = 50) -> Dict:
        """List voice providers"""
        try:
            return self.client.providers.list_voices(page=page, page_size=page_size)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    # ========================================================================
    # KNOWLEDGE BASE METHODS
    # ========================================================================
    
    def list_knowledge_base_files(self) -> Dict:
        """List knowledge base files"""
        try:
            return self.client.knowledge_base.list()
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def upload_knowledge_base_file(self, file_data: str, filename: str) -> Dict:
        """Upload file to knowledge base"""
        try:
            return self.client.knowledge_base.create(file_data, filename)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def attach_knowledge_base(
        self,
        file_ids: List[int],
        agent_id: int,
        when_to_use: Optional[str] = None
    ) -> Dict:
        """Attach files to agent"""
        try:
            return self.client.knowledge_base.attach(
                file_ids=file_ids,
                agent_id=agent_id,
                when_to_use=when_to_use
            )
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    # ========================================================================
    # PHONE NUMBER METHODS
    # ========================================================================
    
    def list_phone_numbers(self, page: int = 1, page_size: int = 10) -> Dict:
        """List phone numbers"""
        try:
            return self.client.phone_number.list(page=page, page_size=page_size)
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise
    
    def attach_phone_number(self, phone_number_id: int, agent_id: int) -> Dict:
        """Attach phone number to agent"""
        try:
            return self.client.phone_number.attach(
                phone_number_id=phone_number_id,
                agent_id=agent_id
            )
        except APIError as e:
            logger.error(f"OmniDimension API Error: {e}")
            raise


# Create global instance
omnidim_service = OmniDimensionService()