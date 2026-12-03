from pydantic import BaseModel, Field


class DID(BaseModel):
    value : str = Field(description="A DID: did:<method>:<method-specific-id>, "
                    "e.g. did:web:example.com:user:something",
        examples=["did:web:example.com:user:something"],
        )
