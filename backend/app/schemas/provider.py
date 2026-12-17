from datetime import date
from decimal import Decimal
from pydantic import BaseModel,ConfigDict
class SanctionRead(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int
    resolution:str|None=None
    infraction:str
    category:str|None=None
    label_status:str
    manual_validation:str
    is_ground_truth:bool
    source_item:str|None=None
    origin_type:str|None=None
    period:str|None=None
    start_date:date|None=None
    end_date:date|None=None
    duration:int|None=None
    fine_amount:Decimal|None=None
class ProviderRead(BaseModel):
    ruc:str
    name:str|None=None
    department:str|None=None
    province:str|None=None
    district:str|None=None
    ubigeo:str|None=None
    sanctions_count:int
class ProviderDetail(ProviderRead):
    sanctions:list[SanctionRead]
class ImportResult(BaseModel):
    source:str
    providers_seen:int
    sanctions_seen:int
    providers_inserted:int
    providers_updated:int
    sanctions_inserted:int
    sanctions_updated:int
    skipped_invalid:int
    message:str
