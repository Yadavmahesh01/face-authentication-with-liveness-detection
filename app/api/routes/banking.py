from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form
)
from sqlalchemy.orm import Session

from fastapi import Depends
from pydantic import BaseModel

from app.core.database import get_db

from fastapi.responses import HTMLResponse

from app.services.banking_service import BankingService
from app.services.chatbot_service import ChatbotService
from app.core.auth import get_current_user


router = APIRouter()

service = BankingService()
chatbot_service = ChatbotService()


class ChatRequest(BaseModel):
    question: str





@router.post(
    "/api/bank/upload"
)
async def upload_pdf(

    pdf: UploadFile = File(...),

    db: Session = Depends(get_db),

    current_user=Depends(get_current_user)

):
    print("=" * 60)
    print("UPLOAD DATABASE")
    print("=" * 60)

    result = service.save_pdf(

    db=db,

    user_id = current_user.employee_id,
    
    pdf_file=pdf

)

    return result



@router.get(

    "/api/bank/statements"

)

def get_statements(

    db: Session = Depends(get_db),

    current_user=Depends(get_current_user)

):
    user_id = current_user.employee_id
    statements = (

        service.storage_service

        .get_user_statements(

            db,

            user_id

        )

    )

    result = []

    for item in statements:

        result.append(

            {

                "id": item.id,

                "bank_name": item.bank_name,

                "period": item.statement_period,

                "opening_balance": item.opening_balance,

                "closing_balance": item.closing_balance,

                "created_at": str(

                    item.created_at

                )

            }

        )

    return result


@router.post(
    "/api/bank/chat"
)
async def ask_chatbot(
    request_data: ChatRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    result = chatbot_service.ask(
        db=db,
        employee_id=current_user.employee_id,
        question=request_data.question
    )
    return result