from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def produtor_obrigatorio(view):
    @wraps(view)
    def envelope(request, *args, **kwargs):
        if not hasattr(request.user, 'produtor'):
            messages.error(request, 'Esta área é de quem produz.')
            return redirect('inicio')
        return view(request, *args, **kwargs)

    return login_required(envelope)
