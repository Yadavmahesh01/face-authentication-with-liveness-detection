from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form
)

router = APIRouter()

frame_buffer = {}

@router.post(
    "/frame"
)
async def receive_frame(

    employee_id: str = Form(...),

    image: UploadFile = File(...)

):

    image_bytes = await image.read()

    if employee_id not in frame_buffer:

        frame_buffer[
            employee_id
        ] = []

    frame_buffer[
        employee_id
    ].append(
        image_bytes
    )

    if len(
        frame_buffer[
            employee_id
        ]
    ) > 30:

        frame_buffer[
            employee_id
        ].pop(0)

    print(

        "FRAME RECEIVED",

        employee_id,

        "TOTAL =",

        len(
            frame_buffer[
                employee_id
            ]
        )

    )

    return {
        "success": True
    }