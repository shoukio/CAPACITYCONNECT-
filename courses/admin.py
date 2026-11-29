from django.contrib import admin

from .models import Course, CourseModule, LearningMaterial, Lesson


class CourseModuleInline(admin.TabularInline):
    model = CourseModule
    extra = 0


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'difficulty', 'status', 'trainer', 'duration_hours')
    list_filter = ('status', 'category', 'difficulty')
    search_fields = ('title', 'description', 'category')
    inlines = (CourseModuleInline,)


@admin.register(CourseModule)
class CourseModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    search_fields = ('title', 'course__title')
    inlines = (LessonInline,)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'order', 'is_preview')
    list_filter = ('is_preview',)
    search_fields = ('title', 'module__title', 'module__course__title')


@admin.register(LearningMaterial)
class LearningMaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'lesson', 'created_at')
    list_filter = ('course',)
    search_fields = ('title', 'course__title', 'lesson__title')
