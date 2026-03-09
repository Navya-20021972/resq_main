class Student(models.Model):
    student_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    photo = models.ImageField(upload_to="students/")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
