from django.db import models

class Tag(models.Model):
    tag_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        db_table = "tags"

    def __str__(self) -> str:
        return self.name