from openai import OpenAI
from config import Config
import json

client = OpenAI(api_key=Config.OPENAI_API_KEY)

class OpenAIService:
    @staticmethod
    def detect_mood(text):
        """Detect user mood from text input using OpenAI"""
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a mood detection expert. Analyze the user's text and return ONLY a JSON object with: {\"mood\": \"one of: happy, sad, anxious, stressed, calm, excited, tired, motivated, frustrated, neutral\", \"confidence\": 0.0-1.0, \"reasoning\": \"brief explanation\"}"
                    },
                    {
                        "role": "user",
                        "content": f"Analyze the mood from this text: {text}"
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            return {"mood": "neutral", "confidence": 0.5, "reasoning": f"Error: {str(e)}"}
    
    @staticmethod
    def extract_tasks(text):
        """Extract structured tasks from unstructured text using OpenAI"""
        try:
            from datetime import datetime
            
            # Get current date in user's timezone (or server local time)
            current_date = datetime.now().strftime("%Y-%m-%d")
            current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": f"""You are a task extraction expert. Extract tasks from unstructured text and return ONLY a JSON object with a "tasks" array.

                        IMPORTANT DATE CONTEXT:
                        - Today's date: {current_date}
                        - Current date and time: {current_datetime}

                        When extracting deadlines:
                        - "today" = {current_date}
                        - "tomorrow" = the day after {current_date}
                        - "next week" = 7 days from {current_date}
                        - Relative dates should be calculated based on TODAY ({current_date})
                        - Always return dates in YYYY-MM-DD format
                        - If no deadline mentioned, use null

                        DURATION EXTRACTION RULES (STRICT):
                        - ONLY extract duration if the user EXPLICITLY mentions a time duration in the text
                        - Examples of valid duration mentions:
                        * "30 minutes", "1 hour", "2 hours", "half an hour"
                        * "take a few days", "will take 3 days", "needs 1 week"
                        * "quick 15 min task", "about 45 minutes"
                        - DO NOT guess or infer duration if not mentioned
                        - DO NOT add default durations
                        - If no duration is mentioned, set estimated_duration to null
                        - Convert all durations to minutes (e.g., "1 hour" = 60, "2 days" = 2880, "30 minutes" = 30)

                        Each task should have:
                        {{
                        "title": "task name",
                        "priority": "high/medium/low",
                        "estimated_duration": number (in minutes) OR null if not mentioned,
                        "deadline": "YYYY-MM-DD" or null,
                        "category": "work/personal/health/other"
                    }}

                    Return format: {{"tasks": [array of tasks]}}"""
                    },
                    {
                        "role": "user",
                        "content": f"Extract tasks from this text: {text}"
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            result = json.loads(response.choices[0].message.content)
            
            if isinstance(result, dict) and 'tasks' in result:
                tasks = result['tasks']
            elif isinstance(result, list):
                tasks = result
            else:
                return []
            
            for task in tasks:
                if task.get('deadline'):
                    deadline = task['deadline']
                    if isinstance(deadline, str) and deadline.lower() in ['today', 'tomorrow', 'now']:
                        if deadline.lower() == 'today':
                            task['deadline'] = current_date
                        elif deadline.lower() == 'tomorrow':
                            from datetime import timedelta
                            tomorrow = datetime.now() + timedelta(days=1)
                            task['deadline'] = tomorrow.strftime("%Y-%m-%d")
                        else:
                            task['deadline'] = current_date
                    elif isinstance(deadline, str):
                        try:
                            datetime.strptime(deadline, "%Y-%m-%d")
                        except ValueError:
                            try:
                                from dateutil import parser
                                parsed_date = parser.parse(deadline)
                                task['deadline'] = parsed_date.strftime("%Y-%m-%d")
                            except:
                                task['deadline'] = None
                else:
                    task['deadline'] = None
                
                if 'estimated_duration' in task:
                    duration = task.get('estimated_duration')
                    if duration is None or duration == '' or duration == 'null':
                        task['estimated_duration'] = None
                    elif isinstance(duration, (int, float)) and duration > 0:
                        task['estimated_duration'] = int(duration)
                    elif isinstance(duration, str):
                        try:
                            parsed_duration = int(float(duration))
                            if parsed_duration > 0:
                                task['estimated_duration'] = parsed_duration
                            else:
                                task['estimated_duration'] = None
                        except:
                            task['estimated_duration'] = None
                    else:
                        task['estimated_duration'] = None
                else:
                    task['estimated_duration'] = None
            
            return tasks
        except Exception as e:
            print(f"Error extracting tasks: {str(e)}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def recommend_tasks(mood, tasks):
        """Recommend tasks based on user mood"""
        try:
            tasks_json = str(tasks)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a productivity expert. Based on the user's mood, recommend which tasks they should focus on. Return ONLY a JSON object with: {\"recommended_tasks\": [task_ids], \"reasoning\": \"explanation\", \"energy_level\": \"high/medium/low\"}"
                    },
                    {
                        "role": "user",
                        "content": f"User mood: {mood}. Available tasks: {tasks_json}. Recommend tasks."
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.5
            )
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            return {"recommended_tasks": [], "reasoning": f"Error: {str(e)}", "energy_level": "medium"}
    
    @staticmethod
    def predict_procrastination(task_history, user_id=None, current_task=None):
        """Predict likelihood of procrastination based on task history and task similarity"""
        try:
            from procrastination_calculator import calculate_procrastination_metrics, calculate_procrastination_score, get_risk_level
            
            metrics = calculate_procrastination_metrics(task_history, user_id=user_id, current_task=current_task)
            base_score = calculate_procrastination_score(metrics, prioritize_similarity=True)
            base_risk = get_risk_level(base_score)
            
            history_json = json.dumps(task_history) if isinstance(task_history, list) else str(task_history)
            metrics_json = json.dumps(metrics)
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a behavioral prediction expert. Analyze task completion history and calculated metrics to predict procrastination likelihood. The base score has been calculated. Provide contextual insights, factors, and personalized suggestions. Return ONLY a JSON object with: {\"likelihood\": 0.0-1.0, \"risk_level\": \"low/medium/high\", \"factors\": [\"factor1\", \"factor2\"], \"suggestions\": [\"suggestion1\", \"suggestion2\"], \"metrics_summary\": \"brief summary\"}"
                    },
                    {
                        "role": "user",
                        "content": f"Task history: {history_json}\n\nCalculated metrics: {metrics_json}\n\nBase procrastination score: {base_score} ({base_risk} risk). Analyze and provide insights."
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            result = json.loads(response.choices[0].message.content)
            
            result['metrics'] = metrics
            result['calculated_score'] = base_score
            
            return result
        except Exception as e:
            try:
                from procrastination_calculator import calculate_procrastination_metrics, calculate_procrastination_score, get_risk_level
                metrics = calculate_procrastination_metrics(task_history, user_id=user_id, current_task=current_task)
                score = calculate_procrastination_score(metrics, prioritize_similarity=True)
                risk = get_risk_level(score)
                
                factors = []
                if metrics['completion_rate'] < 0.5:
                    factors.append(f"Low completion rate ({metrics['completion_rate']*100:.0f}%)")
                if metrics['overdue_count'] > 0:
                    factors.append(f"{metrics['overdue_count']} overdue task(s)")
                if metrics['average_delay_days'] > 0:
                    factors.append(f"Average delay of {metrics['average_delay_days']:.1f} days")
                if metrics['high_priority_pending'] > 0:
                    factors.append(f"{metrics['high_priority_pending']} high-priority task(s) pending")
                
                suggestions = []
                if metrics['overdue_count'] > 0:
                    suggestions.append("Focus on completing overdue tasks first")
                if metrics['high_priority_pending'] > 0:
                    suggestions.append("Prioritize high-priority tasks")
                if metrics['completion_rate'] < 0.5:
                    suggestions.append("Break down large tasks into smaller, manageable steps")
                
                return {
                    "likelihood": score,
                    "risk_level": risk,
                    "factors": factors,
                    "suggestions": suggestions,
                    "metrics": metrics,
                    "calculated_score": score
                }
            except:
                return {"likelihood": 0.5, "risk_level": "medium", "factors": [], "suggestions": [], "metrics": {}, "calculated_score": 0.5}

