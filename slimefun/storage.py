from django.core.files.storage import FileSystemStorage

class CKEditorStorage(FileSystemStorage):
    def get_available_name(self, name, max_length=None):
        name = f"ckeditor/images/{name}"
        return super().get_available_name(name, max_length)