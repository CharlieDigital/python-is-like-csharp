# Demonstrates: FastAPI + Pydantic OpenAPI schema, exported without starting a server
# Guide: docs/pages/how-to/openapi-bindings.md#authoring-endpoints
# Run:   uv run python src/python/scripts/how_to/openapi_bindings/export_openapi.py  # noqa: E501

import json
import sys
from pathlib import Path

from fastapi import APIRouter, FastAPI
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

# 👇 snake_case in Python, camelCase in the spec (and the TypeScript client)
CAMEL = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Contact(BaseModel):
    """A contact stored by the API."""

    model_config = CAMEL

    id: int = Field(description="Unique contact identifier.")
    first_name: str = Field(description="Contact's first name.")
    last_name: str = Field(description="Contact's last name.")


class CreateContactRequest(BaseModel):
    """Payload for creating a contact."""

    model_config = CAMEL

    first_name: str = Field(description="Contact's first name.")
    last_name: str = Field(description="Contact's last name.")


CONTACTS = [
    Contact(id=1, first_name="Ada", last_name="Lovelace"),
    Contact(id=2, first_name="Alan", last_name="Turing"),
]

router = APIRouter(prefix="/contacts", tags=["Contacts"])


# 👇 `operation_id` becomes the client function name (`ListContacts`)
@router.get("/", operation_id="ListContacts")
def list_contacts() -> list[Contact]:
    """Returns all contacts."""
    return CONTACTS


@router.post("/", operation_id="CreateContact", status_code=201)
def create_contact(request: CreateContactRequest) -> Contact:
    """Creates a new contact."""
    contact = Contact(id=len(CONTACTS) + 1, **request.model_dump())
    CONTACTS.append(contact)
    return contact


app = FastAPI(title="Contacts API", version="1.0.0")
app.include_router(router)

if __name__ == "__main__":
    spec = app.openapi()  # Builds the schema in-process; nothing listens on a port

    print(spec["openapi"])  # 3.1.0
    print(sorted(spec["paths"]["/contacts/"]))  # ['get', 'post']
    print(spec["paths"]["/contacts/"]["get"]["operationId"])  # ListContacts
    print(list(spec["components"]["schemas"]["Contact"]["properties"]))
    # ["id", "firstName", "lastName"]

    # Pass a path to write the file: `... export_openapi.py openapi.json`
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(spec, indent=2), encoding="utf-8")
