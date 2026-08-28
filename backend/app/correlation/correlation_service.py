import json
import logging
from datetime import datetime, timedelta, timezone
from app.extensions import db
from app.models import Event, Entity, EntityRelationship, TimelineEvent

logger = logging.getLogger(__name__)


class CorrelationService:
    """Correlate events across multiple data sources."""

    def correlate_events(self, incident_id, investigation_id):
        """Run full correlation pipeline."""
        events = Event.query.filter_by(incident_id=incident_id).all()
        entities = Entity.query.filter_by(incident_id=incident_id).all()

        # Build timeline
        timeline = self._build_timeline(events)

        # Correlate by time proximity
        correlations = self._correlate_by_time(events)

        # Build entity graph
        self._build_entity_relationships(entities, events, incident_id)

        return {
            "timeline": timeline,
            "correlations": correlations,
            "entity_count": len(entities),
        }

    def _build_timeline(self, events):
        """Build sorted timeline from events."""
        timeline = []
        for i, event in enumerate(sorted(events, key=lambda e: e.timestamp or datetime.min.replace(tzinfo=timezone.utc))):
            te = TimelineEvent(
                investigation_id=event.investigation_id,
                event_time=event.timestamp or datetime.now(timezone.utc),
                title=event.title or event.event_type,
                description=event.description,
                event_type=event.event_type,
                source=event.source,
                severity=event.severity,
                sort_order=i,
            )
            db.session.add(te)
            timeline.append(te)
        db.session.commit()
        return timeline

    def _correlate_by_time(self, events, window_seconds=5):
        """Find events that occur within a time window of each other."""
        correlations = []
        sorted_events = sorted(events, key=lambda e: e.timestamp or datetime.min.replace(tzinfo=timezone.utc))
        for i in range(len(sorted_events)):
            for j in range(i + 1, len(sorted_events)):
                e1, e2 = sorted_events[i], sorted_events[j]
                if e1.timestamp and e2.timestamp:
                    diff = abs((e2.timestamp - e1.timestamp).total_seconds())
                    if diff <= window_seconds:
                        correlations.append({
                            "event_a": e1.to_dict(),
                            "event_b": e2.to_dict(),
                            "time_diff_seconds": diff,
                            "correlation_type": "temporal",
                        })
        return correlations

    def _build_entity_relationships(self, entities, events, incident_id):
        """Build relationships between entities based on co-occurrence."""
        for i in range(len(entities)):
            for j in range(i + 1, len(entities)):
                rel = EntityRelationship(
                    entity_a_id=entities[i].id,
                    entity_b_id=entities[j].id,
                    relationship_type="co_occurrence",
                    confidence=0.7,
                )
                db.session.add(rel)
        db.session.commit()

    def correlate_by_location(self, events):
        return []

    def correlate_by_entity(self, events):
        return []

    def correlate_by_identifier(self, identifier_type, identifier_value):
        return []
