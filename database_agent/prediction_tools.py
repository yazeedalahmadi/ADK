import os
import requests
from dotenv import load_dotenv

load_dotenv()


def predict_death_event(
    age: int,
    anaemia: int,
    creatinine_phosphokinase: int,
    diabetes: int,
    ejection_fraction: int,
    high_blood_pressure: int,
    platelets: float,
    serum_creatinine: float,
    serum_sodium: int,
    sex: int,
    smoking: int,
    time: int,
) -> dict:
    """
    Call the deployed heart-failure prediction API.

    Args:
        age: Patient age.
        anaemia: 0 = no, 1 = yes.
        creatinine_phosphokinase: CPK enzyme level.
        diabetes: 0 = no, 1 = yes.
        ejection_fraction: Ejection fraction percentage.
        high_blood_pressure: 0 = no, 1 = yes.
        platelets: Platelet count.
        serum_creatinine: Serum creatinine level.
        serum_sodium: Serum sodium level.
        sex: 0 = female, 1 = male.
        smoking: 0 = no, 1 = yes.
        time: Follow-up period.

    Returns:
        Prediction API response as a dictionary.
    """

    prediction_url = os.getenv("PREDICTION_API_URL")

    if not prediction_url:
        return {
            "status": "error",
            "message": "PREDICTION_API_URL environment variable is not set."
        }

    payload = {
        "age": age,
        "anaemia": anaemia,
        "creatinine_phosphokinase": creatinine_phosphokinase,
        "diabetes": diabetes,
        "ejection_fraction": ejection_fraction,
        "high_blood_pressure": high_blood_pressure,
        "platelets": platelets,
        "serum_creatinine": serum_creatinine,
        "serum_sodium": serum_sodium,
        "sex": sex,
        "smoking": smoking,
        "time": time,
    }

    try:
        response = requests.post(
            prediction_url,
            json=payload,
            timeout=15,
        )

        response.raise_for_status()

        return {
            "status": "success",
            "input": payload,
            "prediction_api_response": response.json(),
        }

    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "message": str(e),
            "input": payload,
        }