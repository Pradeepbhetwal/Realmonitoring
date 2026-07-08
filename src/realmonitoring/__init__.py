"""Real-time fraud monitoring reference project."""

from .types import Transaction, Decision
from .pipeline import FraudMonitoringPipeline
from .api import create_app
from .kafka_adapter import KafkaFraudAdapter

__all__ = [
	"Transaction",
	"Decision",
	"FraudMonitoringPipeline",
	"create_app",
	"KafkaFraudAdapter",
]
