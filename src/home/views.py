from django.views.generic import TemplateView

__all__ = ('IndexView',)


class IndexView(TemplateView):
    template_name = 'home/index.html'
