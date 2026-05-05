from datetime import datetime


def current_year(request):
    """Return the current year so templates can display it in the footer."""
    return {'year': datetime.now().year}
