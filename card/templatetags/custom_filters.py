from django import template
register = template.Library()

@register.simple_tag
def mark_for(marks_dict, stu_id, sub_id):
    """Fetch mark from dict by student and subject"""
    return marks_dict.get((stu_id, sub_id), "")


