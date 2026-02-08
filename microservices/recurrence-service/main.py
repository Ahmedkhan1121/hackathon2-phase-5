"""
Recurrence Service for Todo Application
Handles recurring tasks and pattern generation
"""
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from enum import Enum
from sqlmodel import SQLModel, Field
import croniter
from dateutil import rrule
from dateutil.parser import parse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RecurrencePattern(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    CUSTOM = "custom"

class RecurrenceRule(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    pattern: RecurrencePattern
    interval: int = Field(default=1)  # Every N days/weeks/months/years
    frequency: str  # Cron-like expression
    start_date: datetime
    end_date: Optional[datetime] = None
    max_occurrences: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class RecurrenceService:
    def __init__(self):
        pass

    def generate_next_occurrence(self, rule: RecurrenceRule, last_occurrence: datetime) -> Optional[datetime]:
        """Generate the next occurrence based on the recurrence rule"""
        try:
            if rule.pattern == RecurrencePattern.DAILY:
                return last_occurrence + timedelta(days=rule.interval)
            elif rule.pattern == RecurrencePattern.WEEKLY:
                return last_occurrence + timedelta(weeks=rule.interval)
            elif rule.pattern == RecurrencePattern.MONTHLY:
                # For monthly, we need to handle varying month lengths
                # This is a simplified approach
                from dateutil.relativedelta import relativedelta
                return last_occurrence + relativedelta(months=rule.interval)
            elif rule.pattern == RecurrencePattern.YEARLY:
                from dateutil.relativedelta import relativedelta
                return last_occurrence + relativedelta(years=rule.interval)
            elif rule.pattern == RecurrencePattern.CUSTOM:
                # Use cron expression
                cron_iter = croniter.croniter(rule.frequency, last_occurrence)
                return cron_iter.get_next(datetime)

            return None
        except Exception as e:
            logger.error(f"Error generating next occurrence: {e}")
            return None

    def generate_occurrences_for_period(self, rule: RecurrenceRule, start_date: datetime, end_date: datetime) -> List[datetime]:
        """Generate all occurrences within a given period"""
        occurrences = []
        current_date = start_date

        while current_date <= end_date:
            if rule.end_date and current_date > rule.end_date:
                break

            occurrences.append(current_date)
            current_date = self.generate_next_occurrence(rule, current_date)

            # Prevent infinite loops
            if not current_date or (rule.max_occurrences and len(occurrences) >= rule.max_occurrences):
                break

        return occurrences

    def create_recurring_task_instances(self, template_task: Dict, rule: RecurrenceRule) -> List[Dict]:
        """Create task instances based on recurrence rule"""
        instances = []

        # Calculate occurrences for the next month as an example
        start_date = datetime.utcnow()
        end_date = start_date + timedelta(days=30)  # Next 30 days

        occurrences = self.generate_occurrences_for_period(rule, start_date, end_date)

        for occurrence in occurrences:
            # Create a new task instance based on the template
            instance = template_task.copy()
            instance['id'] = f"{template_task['id']}-{occurrence.strftime('%Y%m%d')}"  # Generate unique ID
            instance['due_date'] = occurrence
            instance['parent_task_id'] = template_task['id']  # Link to parent
            instance['title'] = f"{template_task['title']} ({occurrence.strftime('%m/%d')})"
            instance['created_at'] = occurrence

            instances.append(instance)

        return instances

    def validate_recurrence_rule(self, rule_data: Dict) -> bool:
        """Validate recurrence rule data"""
        try:
            # Validate pattern
            pattern = rule_data.get('pattern')
            if pattern not in RecurrencePattern.__members__.values():
                return False

            # Validate dates
            start_date_str = rule_data.get('start_date')
            end_date_str = rule_data.get('end_date')

            if start_date_str:
                start_date = parse(start_date_str) if isinstance(start_date_str, str) else start_date_str
                if end_date_str:
                    end_date = parse(end_date_str) if isinstance(end_date_str, str) else end_date_str
                    if start_date > end_date:
                        return False

            # Validate interval
            interval = rule_data.get('interval', 1)
            if not isinstance(interval, int) or interval < 1:
                return False

            # Validate max occurrences
            max_occurrences = rule_data.get('max_occurrences')
            if max_occurrences is not None and max_occurrences < 1:
                return False

            return True
        except Exception:
            return False

    async def process_recurring_task_creation(self, task_template: Dict, rule_data: Dict):
        """Process the creation of a recurring task template"""
        if not self.validate_recurrence_rule(rule_data):
            raise ValueError("Invalid recurrence rule")

        # Create recurrence rule
        rule = RecurrenceRule(
            pattern=rule_data['pattern'],
            interval=rule_data.get('interval', 1),
            frequency=rule_data.get('frequency', ''),
            start_date=parse(rule_data['start_date']) if isinstance(rule_data['start_date'], str) else rule_data['start_date'],
            end_date=parse(rule_data['end_date']) if rule_data.get('end_date') else None,
            max_occurrences=rule_data.get('max_occurrences')
        )

        # Generate initial task instances
        instances = self.create_recurring_task_instances(task_template, rule)

        # In a real implementation, we would publish events to create these tasks
        # For now, we'll just return the instances
        return instances

    async def update_recurring_task(self, task_id: str, updates: Dict):
        """Update a recurring task template and regenerate instances"""
        # This would typically update the template and trigger regeneration of future instances
        # For simplicity, we'll just log the update
        logger.info(f"Updating recurring task template {task_id} with {updates}")

        # In a real implementation, we would:
        # 1. Update the task template
        # 2. Update the recurrence rule
        # 3. Regenerate future instances
        # 4. Publish events to update/delete/add task instances
        pass

    async def delete_recurring_task(self, task_id: str):
        """Delete a recurring task template and all its instances"""
        # This would delete the template and all generated instances
        # For simplicity, we'll just log the deletion
        logger.info(f"Deleting recurring task template {task_id}")

        # In a real implementation, we would:
        # 1. Mark the template as deleted
        # 2. Delete all future instances
        # 3. Publish events to remove instances from the system
        pass

# Example usage
async def main():
    service = RecurrenceService()

    # Example recurrence rule for a daily task
    rule_data = {
        'pattern': RecurrencePattern.DAILY,
        'interval': 1,
        'start_date': datetime.utcnow().isoformat(),
        'end_date': (datetime.utcnow() + timedelta(days=365)).isoformat(),  # 1 year
        'max_occurrences': None
    }

    # Example task template
    task_template = {
        'id': 'template-task-1',
        'title': 'Daily Standup Meeting',
        'description': 'Team standup meeting',
        'priority': 'medium',
        'status': 'pending'
    }

    # Generate instances
    instances = await service.process_recurring_task_creation(task_template, rule_data)
    logger.info(f"Generated {len(instances)} task instances")

    for instance in instances[:5]:  # Show first 5 instances
        print(f"Instance: {instance['title']} on {instance['due_date']}")

if __name__ == "__main__":
    asyncio.run(main())