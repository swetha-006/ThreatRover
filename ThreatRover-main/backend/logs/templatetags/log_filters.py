from django import template

register = template.Library()

@register.filter
def count_severity(anomalies, level):
    return len([a for a in anomalies if a.get("severity") == level])