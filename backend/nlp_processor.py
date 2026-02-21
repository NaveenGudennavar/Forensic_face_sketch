class SketchNLP:
    HEAD_MAPPING = {
        "round": "head_e_1",
        "oval": "head_e_2",
        "square": "head_e_3",
        "heart": "head_e_4",
        "diamond": "head_e_5",
        "long": "head_e_6",
        "wide": "head_e_7"
    }

    HAIR_MAPPING = {
        "short": "hair_e_1",
        "long": "hair_e_2",
        "curly": "hair_e_3",
        "wavy": "hair_e_4",
        "straight": "hair_e_5",
        "bald": "hair_e_6",
        "spiky": "hair_e_7",
        "medium": "hair_e_8"
    }

    EYE_MAPPING = {
        "small": "eyes_e_1",
        "medium": "eyes_e_2",
        "large": "eyes_e_3",
        "almond": "eyes_e_4",
        "round": "eyes_e_5",
        "narrow": "eyes_e_6",
        "wide": "eyes_e_7"
    }

    EYEBROW_MAPPING = {
        "thick": "eyeb_e_1",
        "thin": "eyeb_e_2",
        "arched": "eyeb_e_3",
        "straight": "eyeb_e_4",
        "bushy": "eyeb_e_5",
        "curved": "eyeb_e_6"
    }

    NOSE_MAPPING = {
        "small": "nose_e_1",
        "medium": "nose_e_2",
        "large": "nose_e_3",
        "pointed": "nose_e_4",
        "flat": "nose_e_5",
        "wide": "nose_e_6",
        "narrow": "nose_e_7"
    }

    LIP_MAPPING = {
        "thin": "lips_e_1",
        "medium": "lips_e_2",
        "full": "lips_e_3",
        "wide": "lips_e_4",
        "small": "lips_e_5",
        "thick": "lips_e_6"
    }

    FACIAL_HAIR_MAPPING = {
        "mustache": "must_e_1",
        "beard": "beard_e_1",
        "goatee": "beard_e_2",
        "stubble": "beard_e_3",
        "full_beard": "beard_e_1",
        "none": "none"
    }

    @staticmethod
    def get_element_id(mapping, key):
        return mapping.get(key.lower().strip(), "")

    @classmethod
    def get_head_element(cls, head_shape):
        return cls.get_element_id(cls.HEAD_MAPPING, head_shape)

    @classmethod
    def get_hair_element(cls, hair_style):
        return cls.get_element_id(cls.HAIR_MAPPING, hair_style)

    @classmethod
    def get_eye_element(cls, eye_type):
        return cls.get_element_id(cls.EYE_MAPPING, eye_type)

    @classmethod
    def get_eyebrow_element(cls, eyebrow_type):
        return cls.get_element_id(cls.EYEBROW_MAPPING, eyebrow_type)

    @classmethod
    def get_nose_element(cls, nose_type):
        return cls.get_element_id(cls.NOSE_MAPPING, nose_type)

    @classmethod
    def get_lip_element(cls, lip_type):
        return cls.get_element_id(cls.LIP_MAPPING, lip_type)

    @classmethod
    def get_facial_hair_element(cls, facial_hair):
        return cls.get_element_id(cls.FACIAL_HAIR_MAPPING, facial_hair)
