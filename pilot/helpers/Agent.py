import platform

from database.database import save_progress, get_progress_steps
from utils.utils import should_execute_step, generate_app_data, step_already_finished


class Agent:
    def __init__(self, role, project):
        self.role = role
        self.project = project

    def get_common_prompt_data(self, **overrides):
        """
        Build the prompt-data dict that nearly every LLM call needs.

        Returns a dict with the standard keys (name, app_type, app_summary,
        user_stories, user_tasks, architecture, technologies, directory_tree,
        files, previous_features, current_feature).  Callers can override or
        extend any key via keyword arguments.
        """
        data = {
            "name": self.project.args['name'],
            "app_type": self.project.args['app_type'],
            "app_summary": self.project.project_description,
            "user_stories": self.project.user_stories,
            "user_tasks": self.project.user_tasks,
            "architecture": self.project.architecture,
            "technologies": self.project.system_dependencies + self.project.package_dependencies,
            "directory_tree": self.project.get_directory_tree(True),
            "files": self.project.get_all_coded_files(),
            "previous_features": self.project.previous_features,
            "current_feature": self.project.current_feature,
        }
        data.update(overrides)
        return data

    def load_cached_step(self, step_name):
        """
        Check whether *step_name* was already completed for this app.

        If the step is cached **and** should not be re-executed, calls
        `step_already_finished`, then returns the cached step dict.
        Otherwise returns ``None`` so the caller knows it must run the step.
        """
        step = get_progress_steps(self.project.args['app_id'], step_name)
        if step and not should_execute_step(self.project.args['step'], step_name):
            step_already_finished(self.project.args, step)
            return step
        return None

    def save_step(self, data):
        """
        Persist the current step's progress, automatically including
        ``app_data``.
        """
        data.setdefault("app_data", generate_app_data(self.project.args))
        save_progress(self.project.args['app_id'], self.project.current_step, data)