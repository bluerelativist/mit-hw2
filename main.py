from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, constr
import os
import json
from dotenv import load_dotenv

try:
    from openai import OpenAI
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore


class Idea(BaseModel):
    title: constr(strip_whitespace=True, min_length=3)
    objective: constr(strip_whitespace=True, min_length=3)
    activity_steps: List[constr(strip_whitespace=True, min_length=3)] = Field(
        ..., description="Step-by-step plan"
    )
    materials: List[constr(strip_whitespace=True, min_length=1)] = []
    differentiation: Optional[constr(strip_whitespace=True, min_length=3)] = None
    assessment: Optional[constr(strip_whitespace=True, min_length=3)] = None
    time_required: Optional[constr(strip_whitespace=True, min_length=2)] = None
    tech_tools: List[constr(strip_whitespace=True, min_length=2)] = []
    engagement_strategy: Optional[constr(strip_whitespace=True, min_length=3)] = None


class GenerateRequest(BaseModel):
    subject: constr(strip_whitespace=True, min_length=2)
    grade_level: constr(strip_whitespace=True, min_length=1)
    topic: constr(strip_whitespace=True, min_length=2)
    count: int = Field(default=4, ge=3, le=5)


class GenerateResponse(BaseModel):
    ideas: List[Idea]


def build_openai_json_schema():
    return {
        "name": "TeacherEngagementIdeas",
        "schema": {
            "type": "object",
            "properties": {
                "ideas": {
                    "type": "array",
                    "minItems": 3,
                    "maxItems": 5,
                    "items": {
                        "type": "object",
                        "required": [
                            "title",
                            "objective",
                            "activity_steps",
                            "materials",
                            "tech_tools",
                            "engagement_strategy",
                        ],
                        "properties": {
                            "title": {"type": "string"},
                            "objective": {"type": "string"},
                            "activity_steps": {
                                "type": "array",
                                "items": {"type": "string"},
                                "minItems": 3,
                            },
                            "materials": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                            "differentiation": {"type": ["string", "null"]},
                            "assessment": {"type": ["string", "null"]},
                            "time_required": {"type": ["string", "null"]},
                            "tech_tools": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                            "engagement_strategy": {"type": ["string", "null"]},
                        },
                    },
                }
            },
            "required": ["ideas"],
            "additionalProperties": False,
        },
        "strict": True,
    }


def create_app() -> FastAPI:
    # Load environment variables from a local .env file if present
    load_dotenv()
    app = FastAPI(title="Teacher Engagement Idea Generator", version="1.0.0")

    # CORS: allow localhost and common vercel/render domains; can be overridden via ENV
    cors_origins = os.getenv(
        "CORS_ALLOW_ORIGINS",
        ",".join(
            [
                "http://localhost:3000",
                "https://localhost:3000",
                "https://*.vercel.app",
                "https://*.onrender.com",
            ]
        ),
    )
    origins = [o.strip() for o in cors_origins.split(",") if o.strip()]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/generate", response_model=GenerateResponse)
    def generate(req: GenerateRequest):
        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

        if not api_key:
            raise HTTPException(status_code=500, detail="Missing OPENAI_API_KEY")

        if OpenAI is None:
            raise HTTPException(status_code=500, detail="OpenAI SDK not installed")

        client = OpenAI(api_key=api_key)

        system_prompt = (
            "You are an expert instructional coach. Generate concise, practical, and inclusive "
            "classroom engagement ideas that align with the given subject, grade level, and topic. "
            "Favor active learning, accessibility, and evidence-based strategies."
        )

        user_prompt = (
            f"Subject: {req.subject}\n"
            f"Grade Level: {req.grade_level}\n"
            f"Topic: {req.topic}\n"
            f"Number of ideas: {req.count}\n\n"
            "Constraints:\n"
            "- Keep steps actionable and concrete.\n"
            "- Include low-tech options when relevant.\n"
            "- Ensure inclusivity and differentiation.\n"
        )

        try:
            schema = build_openai_json_schema()

            # Use Responses API with JSON schema enforcement when available
            response = client.responses.create(
                model=model,
                temperature=0.6,
                response_format={
                    "type": "json_schema",
                    "json_schema": schema,
                },
                input=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )

            content = response.output[0].content[0].text  # type: ignore[attr-defined]
            data = json.loads(content)

        except Exception as e:  # OpenAI error or JSON parse error
            raise HTTPException(status_code=502, detail=f"OpenAI error: {str(e)}")

        try:
            # Pydantic validation ensures clean output
            validated = GenerateResponse.model_validate(data)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Schema validation failed: {str(e)}")

        return validated

    return app


app = create_app()


