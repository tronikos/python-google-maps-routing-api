"""Models for the Google Maps Routes API."""

from __future__ import annotations

import datetime
import logging
from dataclasses import dataclass, field
from enum import StrEnum

from mashumaro.config import BaseConfig
from mashumaro.mixins.json import DataClassJSONMixin

_LOGGER = logging.getLogger(__name__)


class ApiStrEnum(StrEnum):
    """A StrEnum that tolerates values the API added after this library was released.

    Google keeps adding values to these enums. Rather than failing to parse the whole
    response, an unknown value falls back to the first member, which is by convention
    the ``*_UNSPECIFIED`` one.
    """

    @classmethod
    def _missing_(cls, value: object) -> ApiStrEnum:
        """Fall back to the unspecified member for values not known to this library."""
        unspecified = next(iter(cls))
        _LOGGER.warning(
            "Unknown %s value %r returned by the API, falling back to %s. "
            "Please report this at https://github.com/tronikos/python-google-maps-routing-api/issues",
            cls.__name__,
            value,
            unspecified,
        )
        return unspecified


class BaseModel(DataClassJSONMixin):
    """Base class for all models."""

    class Config(BaseConfig):
        """Serialize using the camelCase names the API uses, so models round-trip."""

        serialize_by_alias = True
        allow_deserialization_not_by_alias = True
        omit_none = True


def _parse_duration(value: str) -> datetime.timedelta:
    """Parse a proto JSON Duration like "581s" or "581.500s"."""
    return datetime.timedelta(seconds=float(value.removesuffix("s")))


def _serialize_duration(value: datetime.timedelta) -> str:
    """Serialize a timedelta into the proto JSON Duration format, like "581s"."""
    seconds = value.total_seconds()
    if seconds.is_integer():
        return f"{int(seconds)}s"
    return f"{seconds}s"


class TravelMode(ApiStrEnum):
    """A travel mode.

    See https://developers.google.com/maps/documentation/routes/reference/rest/v2/RouteTravelMode
    """

    TRAVEL_MODE_UNSPECIFIED = "TRAVEL_MODE_UNSPECIFIED"
    DRIVE = "DRIVE"
    BICYCLE = "BICYCLE"
    WALK = "WALK"
    TWO_WHEELER = "TWO_WHEELER"
    TRUCK = "TRUCK"
    TRANSIT = "TRANSIT"


class RoutingPreference(ApiStrEnum):
    """An enum that specifies factors to take into consideration when calculating routes.

    See https://developers.google.com/maps/documentation/routes/reference/rest/v2/RoutingPreference
    """

    ROUTING_PREFERENCE_UNSPECIFIED = "ROUTING_PREFERENCE_UNSPECIFIED"
    TRAFFIC_UNAWARE = "TRAFFIC_UNAWARE"
    TRAFFIC_AWARE = "TRAFFIC_AWARE"
    TRAFFIC_AWARE_OPTIMAL = "TRAFFIC_AWARE_OPTIMAL"


class Units(ApiStrEnum):
    """A unit of measurement.

    See https://developers.google.com/maps/documentation/routes/reference/rest/v2/Units
    """

    UNITS_UNSPECIFIED = "UNITS_UNSPECIFIED"
    METRIC = "METRIC"
    IMPERIAL = "IMPERIAL"


class TrafficModel(ApiStrEnum):
    """The assumptions to use when calculating time in traffic.

    See https://developers.google.com/maps/documentation/routes/reference/rest/v2/TrafficModel
    """

    TRAFFIC_MODEL_UNSPECIFIED = "TRAFFIC_MODEL_UNSPECIFIED"
    BEST_GUESS = "BEST_GUESS"
    PESSIMISTIC = "PESSIMISTIC"
    OPTIMISTIC = "OPTIMISTIC"


class TransitRoutingPreference(ApiStrEnum):
    """Specifies preferences for transit routes.

    See https://developers.google.com/maps/documentation/routes/reference/rest/v2/TransitPreferences
    """

    TRANSIT_ROUTING_PREFERENCE_UNSPECIFIED = "TRANSIT_ROUTING_PREFERENCE_UNSPECIFIED"
    LESS_WALKING = "LESS_WALKING"
    FEWER_TRANSFERS = "FEWER_TRANSFERS"


class TransitTravelMode(ApiStrEnum):
    """A transit travel mode.

    See https://developers.google.com/maps/documentation/routes/reference/rest/v2/TransitPreferences
    """

    TRANSIT_TRAVEL_MODE_UNSPECIFIED = "TRANSIT_TRAVEL_MODE_UNSPECIFIED"
    BUS = "BUS"
    SUBWAY = "SUBWAY"
    TRAIN = "TRAIN"
    LIGHT_RAIL = "LIGHT_RAIL"
    RAIL = "RAIL"


class TransitVehicleType(ApiStrEnum):
    """The type of vehicle used on a transit route.

    See https://developers.google.com/maps/documentation/routes/reference/rest/v2/TopLevel/computeRoutes#transitvehicletype
    """

    TRANSIT_VEHICLE_TYPE_UNSPECIFIED = "TRANSIT_VEHICLE_TYPE_UNSPECIFIED"
    BUS = "BUS"
    CABLE_CAR = "CABLE_CAR"
    COMMUTER_TRAIN = "COMMUTER_TRAIN"
    FERRY = "FERRY"
    FUNICULAR = "FUNICULAR"
    GONDOLA_LIFT = "GONDOLA_LIFT"
    HEAVY_RAIL = "HEAVY_RAIL"
    HIGH_SPEED_TRAIN = "HIGH_SPEED_TRAIN"
    INTERCITY_BUS = "INTERCITY_BUS"
    LONG_DISTANCE_TRAIN = "LONG_DISTANCE_TRAIN"
    METRO_RAIL = "METRO_RAIL"
    MONORAIL = "MONORAIL"
    OTHER = "OTHER"
    RAIL = "RAIL"
    SHARE_TAXI = "SHARE_TAXI"
    SUBWAY = "SUBWAY"
    TRAM = "TRAM"
    TROLLEYBUS = "TROLLEYBUS"


@dataclass
class LocalizedText(BaseModel):
    """Localized variant of a text in a particular language."""

    text: str | None = None
    """Localized string in the language corresponding to languageCode below."""

    language_code: str | None = field(default=None, metadata={"alias": "languageCode"})
    """The text's BCP-47 language code, such as "en-US" or "sr-Latn"."""


@dataclass
class RouteLocalizedValues(BaseModel):
    """Text representations of certain properties of a route."""

    distance: LocalizedText | None = None
    """The travel distance represented as text."""

    duration: LocalizedText | None = None
    """The duration taking traffic conditions into consideration, represented as text."""

    static_duration: LocalizedText | None = field(default=None, metadata={"alias": "staticDuration"})
    """The duration without taking traffic conditions into consideration, represented as text."""


@dataclass
class RouteLegLocalizedValues(BaseModel):
    """Text representations of certain properties of a leg of a route."""

    distance: LocalizedText | None = None
    """The travel distance of the leg represented as text."""

    duration: LocalizedText | None = None
    """The duration of the leg taking traffic conditions into consideration, represented as text."""

    static_duration: LocalizedText | None = field(default=None, metadata={"alias": "staticDuration"})
    """The duration of the leg without taking traffic conditions into consideration, represented as text."""


@dataclass
class NavigationInstruction(BaseModel):
    """A navigation instruction, for example turn left or merge."""

    maneuver: str | None = None
    """The navigation maneuver, for example TURN_LEFT."""

    instructions: str | None = None
    """The instructions for navigating this step, rendered as a text string."""


@dataclass
class TransitStop(BaseModel):
    """Information about a transit stop."""

    name: str | None = None
    """The name of the transit stop."""


@dataclass
class TransitStopDetails(BaseModel):
    """Details about the transit stops of a step."""

    arrival_stop: TransitStop | None = field(default=None, metadata={"alias": "arrivalStop"})
    """The stop where the vehicle arrives at the end of the step."""

    arrival_time: datetime.datetime | None = field(default=None, metadata={"alias": "arrivalTime"})
    """The estimated time of arrival for the step."""

    departure_stop: TransitStop | None = field(default=None, metadata={"alias": "departureStop"})
    """The stop where the vehicle departs at the start of the step."""

    departure_time: datetime.datetime | None = field(default=None, metadata={"alias": "departureTime"})
    """The estimated time of departure for the step."""


@dataclass
class TransitVehicle(BaseModel):
    """Information about a vehicle used in transit routes."""

    name: LocalizedText | None = None
    """The name of this vehicle, capitalized."""

    type: TransitVehicleType | None = None
    """The type of vehicle used."""

    icon_uri: str | None = field(default=None, metadata={"alias": "iconUri"})
    """The URI for an icon associated with this vehicle type."""

    local_icon_uri: str | None = field(default=None, metadata={"alias": "localIconUri"})
    """The URI for the icon associated with this vehicle type, based on the local transport signage."""


@dataclass
class TransitLine(BaseModel):
    """Information about a transit line."""

    name: str | None = None
    """The full name of this transit line, for example "8 Avenue Local"."""

    uri: str | None = None
    """The URI for this transit line as provided by the transit agency."""

    color: str | None = None
    """The color commonly used in signage for this line, represented in hexadecimal."""

    icon_uri: str | None = field(default=None, metadata={"alias": "iconUri"})
    """The URI for the icon associated with this line."""

    name_short: str | None = field(default=None, metadata={"alias": "nameShort"})
    """The short name of this transit line, normally a line number such as "M7" or "355"."""

    text_color: str | None = field(default=None, metadata={"alias": "textColor"})
    """The color commonly used in text on signage for this line, represented in hexadecimal."""

    vehicle: TransitVehicle | None = None
    """The type of vehicle that operates on this transit line."""


@dataclass
class RouteLegStepTransitDetails(BaseModel):
    """Additional information for a step related to transit routes."""

    stop_details: TransitStopDetails | None = field(default=None, metadata={"alias": "stopDetails"})
    """Information about the arrival and departure stops for the step."""

    headsign: str | None = None
    """The direction in which to travel on this line, as marked on the vehicle or at the departure stop."""

    headway: datetime.timedelta | None = field(
        default=None, metadata={"deserialize": _parse_duration, "serialize": _serialize_duration}
    )
    """The expected time between departures from the same stop at this time."""

    transit_line: TransitLine | None = field(default=None, metadata={"alias": "transitLine"})
    """Information about the transit line used in this step."""

    stop_count: int | None = field(default=None, metadata={"alias": "stopCount"})
    """The number of stops from the departure to the arrival stop, including the arrival stop."""

    trip_short_text: str | None = field(default=None, metadata={"alias": "tripShortText"})
    """The text that appears in schedules and sign boards to identify a transit trip to passengers."""


@dataclass
class RouteLegStep(BaseModel):
    """A leg step, the smallest unit of a route."""

    distance_meters: int | None = field(default=None, metadata={"alias": "distanceMeters"})
    """The travel distance of this step, in meters."""

    static_duration: datetime.timedelta | None = field(
        default=None,
        metadata={"alias": "staticDuration", "deserialize": _parse_duration, "serialize": _serialize_duration},
    )
    """The duration of travel through this step without taking traffic conditions into consideration."""

    navigation_instruction: NavigationInstruction | None = field(default=None, metadata={"alias": "navigationInstruction"})
    """The navigation instructions for this step."""

    travel_mode: TravelMode | None = field(default=None, metadata={"alias": "travelMode"})
    """The travel mode used for this step."""

    transit_details: RouteLegStepTransitDetails | None = field(default=None, metadata={"alias": "transitDetails"})
    """Details pertaining to this step if the travel mode is TRANSIT."""


@dataclass
class RouteLeg(BaseModel):
    """A leg, the part of a route between one waypoint and the next."""

    distance_meters: int | None = field(default=None, metadata={"alias": "distanceMeters"})
    """The travel distance of the leg, in meters."""

    duration: datetime.timedelta | None = field(
        default=None, metadata={"deserialize": _parse_duration, "serialize": _serialize_duration}
    )
    """The length of time needed to travel the leg, taking traffic conditions into consideration."""

    static_duration: datetime.timedelta | None = field(
        default=None,
        metadata={"alias": "staticDuration", "deserialize": _parse_duration, "serialize": _serialize_duration},
    )
    """The duration of traveling the leg, calculated without taking traffic conditions into consideration."""

    localized_values: RouteLegLocalizedValues | None = field(default=None, metadata={"alias": "localizedValues"})
    """Text representations of certain properties of the leg."""

    steps: list[RouteLegStep] = field(default_factory=list)
    """The steps of the leg."""


@dataclass
class Route(BaseModel):
    """A route, consisting of a series of connected road segments joining an origin and a destination."""

    distance_meters: int | None = field(default=None, metadata={"alias": "distanceMeters"})
    """The travel distance of the route, in meters."""

    duration: datetime.timedelta | None = field(
        default=None, metadata={"deserialize": _parse_duration, "serialize": _serialize_duration}
    )
    """The length of time needed to travel the route, taking traffic conditions into consideration."""

    static_duration: datetime.timedelta | None = field(
        default=None,
        metadata={"alias": "staticDuration", "deserialize": _parse_duration, "serialize": _serialize_duration},
    )
    """The duration of traveling the route, calculated without taking traffic conditions into consideration."""

    localized_values: RouteLocalizedValues | None = field(default=None, metadata={"alias": "localizedValues"})
    """Text representations of certain properties of the route."""

    legs: list[RouteLeg] = field(default_factory=list)
    """The legs that make up the route."""


@dataclass
class ComputeRoutesResponse(BaseModel):
    """ComputeRoutes response message.

    See https://developers.google.com/maps/documentation/routes/reference/rest/v2/TopLevel/computeRoutes
    """

    routes: list[Route] = field(default_factory=list)
    """The computed routes, up to three when computeAlternativeRoutes is set."""


@dataclass
class LatLng(BaseModel):
    """A latitude/longitude pair on the Earth, represented as degrees."""

    latitude: float
    """The latitude in degrees. It must be in the range [-90.0, +90.0]."""

    longitude: float
    """The longitude in degrees. It must be in the range [-180.0, +180.0]."""


@dataclass
class Location(BaseModel):
    """A point on the Earth, with an optional heading."""

    lat_lng: LatLng = field(metadata={"alias": "latLng"})
    """The latitude and longitude of the waypoint."""

    heading: int | None = None
    """The compass heading associated with the direction of the flow of traffic, in degrees."""


@dataclass
class Waypoint(BaseModel):
    """A waypoint, encapsulating a route waypoint.

    Only one of location, placeId and address is set.
    """

    location: Location | None = None
    """A point on the Earth, with an optional heading."""

    place_id: str | None = field(default=None, metadata={"alias": "placeId"})
    """The POI Place Id associated with the waypoint."""

    address: str | None = None
    """A human readable address or a plus code, for example "Mountain View, CA"."""
