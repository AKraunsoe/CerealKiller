import csv
from pathlib import Path
from .cereal import Cereal, CerealImage
from .mongo.cereal_queries import add_cereal

path = Path("cereal.csv")

async def parse_csv() -> None:
    try:
        with path.open(encoding="utf-8", newline="") as file:
            lines = (line.rstrip("\r\n").removesuffix(",,") for line in file)
            rows = csv.DictReader(lines, delimiter=";")
            #print(rows)
            next(rows, None)
            index = -1
            for row in rows:
                index += 1
                try:
                    cereal = Cereal.model_validate(row)

                    image_dir = Path("Cereal Pictures")
                    name = row["name"]

                    for extension, content_type in ((".jpg", "image/jpeg"), (".png", "image/png")):
                        for stem in (name, name.replace(" ", "")):
                            image_path = image_dir / f"{stem}{extension}"
                            try:
                                data = image_path.read_bytes()
                            except FileNotFoundError:
                                continue

                            cereal.image = CerealImage(
                                filename=image_path.name,
                                content_type=content_type,
                                data=data,
                            )
                            break

                        if cereal.image is not None:
                            break
                    try:
                        #print(cereal)
                        await add_cereal(cereal)
                    except Exception as ex:
                        print(f"Error inserting into db {ex}")
                except Exception as exe:
                    print(f"Error on line {index} with the following {exe}")
                #print(row)


    except Exception as e:
        raise Exception(
            "The following error occurred: ", e)
