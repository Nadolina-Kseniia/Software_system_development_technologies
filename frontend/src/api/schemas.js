// ПОРОЖДЁННЫЙ ФАЙЛ. Не править руками.
// Источник: docs/api/openapi.yaml · Пересоздать: npm run schemas
export const schemas = {
  "definitions": {
    "LoginRequest": {
      "type": "object",
      "required": [
        "email",
        "password"
      ],
      "properties": {
        "email": {
          "type": "string",
          "format": "email"
        },
        "password": {
          "type": "string",
          "minLength": 8
        }
      }
    },
    "RefreshRequest": {
      "type": "object",
      "required": [
        "refresh_token"
      ],
      "properties": {
        "refresh_token": {
          "type": "string"
        }
      }
    },
    "TokenPair": {
      "type": "object",
      "required": [
        "access_token",
        "refresh_token",
        "expires_in"
      ],
      "properties": {
        "access_token": {
          "type": "string",
          "description": "JWT с полем sub"
        },
        "refresh_token": {
          "type": "string"
        },
        "expires_in": {
          "type": "integer",
          "description": "Срок действия access-токена в секундах"
        }
      }
    },
    "ParkingSpotKind": {
      "type": "string",
      "description": "Вид парковочного места. Расширяемое перечисление: новое значение\nможет быть добавлено без новой версии API. Клиент обязан показать\nместо, а не падать.\n",
      "x-extensible-enum": true
    },
    "ReservationStatus": {
      "type": "string",
      "description": "Состояние брони. Расширяемое перечисление: новое значение\nможет быть добавлено без новой версии API.\n",
      "x-extensible-enum": true
    },
    "BusyInterval": {
      "type": "object",
      "required": [
        "starts_at",
        "ends_at"
      ],
      "properties": {
        "starts_at": {
          "type": "string",
          "format": "date-time"
        },
        "ends_at": {
          "type": "string",
          "format": "date-time"
        }
      }
    },
    "ParkingSpot": {
      "type": "object",
      "required": [
        "id",
        "code",
        "kind",
        "capacity",
        "is_available",
        "busy_intervals",
        "max_minutes"
      ],
      "properties": {
        "id": {
          "type": "string",
          "format": "uuid"
        },
        "code": {
          "type": "string",
          "description": "Человекочитаемый код места, например P-1"
        },
        "kind": {
          "$ref": "#/definitions/ParkingSpotKind"
        },
        "capacity": {
          "type": "integer",
          "minimum": 1
        },
        "is_available": {
          "type": "boolean"
        },
        "busy_intervals": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/BusyInterval"
          }
        },
        "max_minutes": {
          "type": "integer",
          "description": "Максимальная длительность брони в минутах"
        }
      }
    },
    "ParkingSpotListResponse": {
      "type": "object",
      "required": [
        "items"
      ],
      "properties": {
        "items": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/ParkingSpot"
          }
        }
      }
    },
    "CreateReservationRequest": {
      "type": "object",
      "required": [
        "spot_id",
        "starts_at",
        "ends_at"
      ],
      "properties": {
        "spot_id": {
          "type": "string",
          "format": "uuid"
        },
        "starts_at": {
          "type": "string",
          "format": "date-time"
        },
        "ends_at": {
          "type": "string",
          "format": "date-time"
        }
      }
    },
    "Reservation": {
      "type": "object",
      "required": [
        "id",
        "spot_id",
        "user_id",
        "starts_at",
        "ends_at",
        "status",
        "created_at"
      ],
      "properties": {
        "id": {
          "type": "string",
          "format": "uuid"
        },
        "spot_id": {
          "type": "string",
          "format": "uuid"
        },
        "spot_code": {
          "type": "string",
          "description": "Код места. Необязательное поле в схеме, но обязательное\nдля потребителя: без него для показа подтверждения нужен\nвторой запрос за списком мест.\n"
        },
        "user_id": {
          "type": "string",
          "format": "uuid"
        },
        "starts_at": {
          "type": "string",
          "format": "date-time"
        },
        "ends_at": {
          "type": "string",
          "format": "date-time"
        },
        "status": {
          "$ref": "#/definitions/ReservationStatus"
        },
        "created_at": {
          "type": "string",
          "format": "date-time"
        }
      }
    },
    "ReservationListResponse": {
      "type": "object",
      "required": [
        "items"
      ],
      "properties": {
        "items": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Reservation"
          }
        }
      }
    },
    "Problem": {
      "type": "object",
      "required": [
        "type",
        "title",
        "status"
      ],
      "properties": {
        "type": {
          "type": "string",
          "format": "uri",
          "description": "URI, идентифицирующий вид ошибки"
        },
        "title": {
          "type": "string"
        },
        "status": {
          "type": "integer"
        },
        "detail": {
          "type": "string",
          "description": "Текст для разработчика, не для показа пользователю"
        },
        "instance": {
          "type": "string",
          "format": "uri"
        },
        "request_id": {
          "type": "string",
          "description": "Идентификатор обращения для журнала"
        },
        "errors": {
          "type": "array",
          "description": "Ошибки проверки запроса по полям",
          "items": {
            "type": "object",
            "required": [
              "field",
              "message"
            ],
            "properties": {
              "field": {
                "type": "string"
              },
              "message": {
                "type": "string"
              }
            }
          }
        }
      }
    }
  },
  "LoginRequest": {
    "type": "object",
    "required": [
      "email",
      "password"
    ],
    "properties": {
      "email": {
        "type": "string",
        "format": "email"
      },
      "password": {
        "type": "string",
        "minLength": 8
      }
    }
  },
  "RefreshRequest": {
    "type": "object",
    "required": [
      "refresh_token"
    ],
    "properties": {
      "refresh_token": {
        "type": "string"
      }
    }
  },
  "TokenPair": {
    "type": "object",
    "required": [
      "access_token",
      "refresh_token",
      "expires_in"
    ],
    "properties": {
      "access_token": {
        "type": "string",
        "description": "JWT с полем sub"
      },
      "refresh_token": {
        "type": "string"
      },
      "expires_in": {
        "type": "integer",
        "description": "Срок действия access-токена в секундах"
      }
    }
  },
  "ParkingSpotKind": {
    "type": "string",
    "description": "Вид парковочного места. Расширяемое перечисление: новое значение\nможет быть добавлено без новой версии API. Клиент обязан показать\nместо, а не падать.\n",
    "x-extensible-enum": true
  },
  "ReservationStatus": {
    "type": "string",
    "description": "Состояние брони. Расширяемое перечисление: новое значение\nможет быть добавлено без новой версии API.\n",
    "x-extensible-enum": true
  },
  "BusyInterval": {
    "type": "object",
    "required": [
      "starts_at",
      "ends_at"
    ],
    "properties": {
      "starts_at": {
        "type": "string",
        "format": "date-time"
      },
      "ends_at": {
        "type": "string",
        "format": "date-time"
      }
    }
  },
  "ParkingSpot": {
    "type": "object",
    "required": [
      "id",
      "code",
      "kind",
      "capacity",
      "is_available",
      "busy_intervals",
      "max_minutes"
    ],
    "properties": {
      "id": {
        "type": "string",
        "format": "uuid"
      },
      "code": {
        "type": "string",
        "description": "Человекочитаемый код места, например P-1"
      },
      "kind": {
        "$ref": "#/definitions/ParkingSpotKind"
      },
      "capacity": {
        "type": "integer",
        "minimum": 1
      },
      "is_available": {
        "type": "boolean"
      },
      "busy_intervals": {
        "type": "array",
        "items": {
          "$ref": "#/definitions/BusyInterval"
        }
      },
      "max_minutes": {
        "type": "integer",
        "description": "Максимальная длительность брони в минутах"
      }
    }
  },
  "ParkingSpotListResponse": {
    "type": "object",
    "required": [
      "items"
    ],
    "properties": {
      "items": {
        "type": "array",
        "items": {
          "$ref": "#/definitions/ParkingSpot"
        }
      }
    }
  },
  "CreateReservationRequest": {
    "type": "object",
    "required": [
      "spot_id",
      "starts_at",
      "ends_at"
    ],
    "properties": {
      "spot_id": {
        "type": "string",
        "format": "uuid"
      },
      "starts_at": {
        "type": "string",
        "format": "date-time"
      },
      "ends_at": {
        "type": "string",
        "format": "date-time"
      }
    }
  },
  "Reservation": {
    "type": "object",
    "required": [
      "id",
      "spot_id",
      "user_id",
      "starts_at",
      "ends_at",
      "status",
      "created_at"
    ],
    "properties": {
      "id": {
        "type": "string",
        "format": "uuid"
      },
      "spot_id": {
        "type": "string",
        "format": "uuid"
      },
      "spot_code": {
        "type": "string",
        "description": "Код места. Необязательное поле в схеме, но обязательное\nдля потребителя: без него для показа подтверждения нужен\nвторой запрос за списком мест.\n"
      },
      "user_id": {
        "type": "string",
        "format": "uuid"
      },
      "starts_at": {
        "type": "string",
        "format": "date-time"
      },
      "ends_at": {
        "type": "string",
        "format": "date-time"
      },
      "status": {
        "$ref": "#/definitions/ReservationStatus"
      },
      "created_at": {
        "type": "string",
        "format": "date-time"
      }
    }
  },
  "ReservationListResponse": {
    "type": "object",
    "required": [
      "items"
    ],
    "properties": {
      "items": {
        "type": "array",
        "items": {
          "$ref": "#/definitions/Reservation"
        }
      }
    }
  },
  "Problem": {
    "type": "object",
    "required": [
      "type",
      "title",
      "status"
    ],
    "properties": {
      "type": {
        "type": "string",
        "format": "uri",
        "description": "URI, идентифицирующий вид ошибки"
      },
      "title": {
        "type": "string"
      },
      "status": {
        "type": "integer"
      },
      "detail": {
        "type": "string",
        "description": "Текст для разработчика, не для показа пользователю"
      },
      "instance": {
        "type": "string",
        "format": "uri"
      },
      "request_id": {
        "type": "string",
        "description": "Идентификатор обращения для журнала"
      },
      "errors": {
        "type": "array",
        "description": "Ошибки проверки запроса по полям",
        "items": {
          "type": "object",
          "required": [
            "field",
            "message"
          ],
          "properties": {
            "field": {
              "type": "string"
            },
            "message": {
              "type": "string"
            }
          }
        }
      }
    }
  }
};
