from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, create_model, StrictStr, FiniteFloat
from typing import Annotated
class Input(BaseModel):
    model_config=ConfigDict(extra='forbid')
class Credentials(Input):
    email: str = Field(min_length=3,max_length=254,pattern=r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
    password: str = Field(min_length=12,max_length=128)
class Refresh(Input):
    refresh_token: str
RAW_FIELDS = "Age Deductible Month WeekOfMonth DayOfWeek Make AccidentArea DayOfWeekClaimed MonthClaimed WeekOfMonthClaimed Sex MaritalStatus Fault PolicyType VehicleCategory VehiclePrice DriverRating Days_Policy_Accident Days_Policy_Claim PastNumberOfClaims AgeOfVehicle AgeOfPolicyHolder PoliceReportFiled WitnessPresent AgentType AddressChange_Claim NumberOfCars Year BasePolicy".split()
ModelFeatures = create_model('ModelFeatures', __base__=Input, **{
    field: ((Annotated[FiniteFloat, Field(strict=True)] | None) if field in ('Age','Deductible') else (StrictStr | None), ...)
    for field in RAW_FIELDS
})
class ClaimInput(Input):
    features: ModelFeatures
    details: dict = Field(default_factory=dict)
class PredictInput(Input):
    claim_id: str
    model_id: Literal['overall_selected','research_ann']
class InvestigationInput(Input):
    claim_id: str
    notes: str = Field(default='',max_length=10000)
class InvestigationUpdate(Input):
    status: Literal['open','in_progress','closed']
    notes: str = Field(max_length=10000)

from datetime import datetime
from typing import Generic, TypeVar
class RowOutput(BaseModel):
    id: str
    created_at: datetime
    updated_at: datetime
class UserOutput(RowOutput):
    email: str
    role: str
class TokenOutput(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
class ClaimOutput(RowOutput):
    user_id: str
    features: ModelFeatures
    details: dict
    deleted: bool
class PredictionResult(BaseModel):
    fraud_probability: float
    calibrated_probability: float | None
    probability_for_decision: float
    risk_score: float
    risk_category: str
    selected_decision_threshold: float
    model_identifier: str
    investigation_priority: str
    calibration_method: str
    model_id: str
    model_version: str
    calibration_status: str
class PredictionOutput(RowOutput):
    claim_id: str
    model_id: str
    features_snapshot: ModelFeatures
    result: PredictionResult
class InvestigationOutput(RowOutput):
    claim_id: str
    investigator_id: str
    status: str
    notes: str
class HistoryOutput(RowOutput):
    investigation_id: str
    actor_id: str
    status: str
    notes: str
T=TypeVar('T')
class Page(BaseModel,Generic[T]):
    items: list[T]
    offset: int
    limit: int
