import json
from typing import List, Optional
from unittest import result
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import mydb, cursor

app=FastAPI(title="Movie Ticket Booking Reservation System")

class Ticket(BaseModel):
    customer_name: str
    customer_contact: str
    movie_name: str
    theatre_name: str
    show_date: str
    show_time: str
    seat_number: List[str]

class UpdateTicket(BaseModel):
    customer_name: Optional[str] = None
    customer_contact: Optional[str] = None
    movie_name: Optional[str] = None
    theatre_name: Optional[str] = None
    show_date: Optional[str] = None
    show_time: Optional[str] = None
    seat_number: Optional[List[str]] = None


all_seats = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8', 'E9', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'G1', 'G2', 'G3', 'G4', 'G5', 'G6', 'G7', 'G8', 'G9', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8', 'H9', 'I1', 'I2', 'I3', 'I4', 'I5', 'I6', 'I7', 'I8', 'I9', 'J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J7', 'J8', 'J9', 'K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7', 'K8', 'K9', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8', 'L9', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8', 'M9', 'N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7', 'N8', 'N9', 'O1', 'O2', 'O3', 'O4', 'O5', 'O6', 'O7', 'O8', 'O9', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'Q7', 'Q8', 'Q9', 'R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8', 'R9', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'U1', 'U2', 'U3', 'U4', 'U5', 'U6', 'U7', 'U8', 'U9', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'V7', 'V8', 'V9', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', 'W8', 'W9', 'X1', 'X2', 'X3', 'X4', 'X5', 'X6', 'X7', 'X8', 'X9', 'Y1', 'Y2', 'Y3', 'Y4', 'Y5', 'Y6', 'Y7', 'Y8', 'Y9', 'Z1', 'Z2', 'Z3', 'Z4', 'Z5', 'Z6', 'Z7', 'Z8', 'Z9']

#Book ticket
@app.post("/book")
def book_ticket(ticket: Ticket):
    try:
        # Validate seat numbers
        if not set(ticket.seat_number).issubset(set(all_seats)):
            raise HTTPException(status_code=400, detail="Invalid seat number(s)")

        # Fetch already booked seats for the same show
        sql = """
        SELECT seat_number
        FROM bookings
        WHERE movie_name=%s
        AND theatre_name=%s
        AND show_date=%s
        AND show_time=%s
        """

        cursor.execute(sql, (
            ticket.movie_name,
            ticket.theatre_name,
            ticket.show_date,
            ticket.show_time
        ))

        booked = cursor.fetchall()

        booked_seats = []

        for row in booked:
            booked_seats.extend(json.loads(row["seat_number"]))

        duplicate = set(ticket.seat_number).intersection(set(booked_seats))

        if duplicate:
            raise HTTPException(
                status_code=400,
                detail=f"Seat(s) already booked: {list(duplicate)}"
            )

        price = 333
        total_price = len(ticket.seat_number) * price

        sql = """
        INSERT INTO bookings(
            customer_name,
            customer_contact,
            movie_name,
            theatre_name,
            show_date,
            show_time,
            seat_number,
            ticket_price,
            payment_status,
            reservation_status
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        values = (
            ticket.customer_name,
            ticket.customer_contact,
            ticket.movie_name,
            ticket.theatre_name,
            ticket.show_date,
            ticket.show_time,
            json.dumps(ticket.seat_number),
            total_price,
            "success",
            "confirmed"
        )

        cursor.execute(sql, values)
        mydb.commit()

        return {
            "message": "Ticket booked successfully",
            "seats": ticket.seat_number,
            "total_price": total_price
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.patch("/update_ticket/{id}")
def update_ticket(id: int, ticket: UpdateTicket):
    try:
        sql = "SELECT * FROM bookings WHERE id = %s"
        cursor.execute(sql, (id,))
        result = cursor.fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Booking not found")

        price = 333

        if ticket.seat_number is not None:

            if not set(ticket.seat_number).issubset(set(all_seats)):
                raise HTTPException(status_code=400, detail="Invalid seat number(s)")

            sql = """
            SELECT seat_number
            FROM bookings
            WHERE movie_name=%s
            AND theatre_name=%s
            AND show_date=%s
            AND show_time=%s
            AND id != %s
            """

            cursor.execute(sql, (
                ticket.movie_name or result["movie_name"],
                ticket.theatre_name or result["theatre_name"],
                ticket.show_date or result["show_date"],
                ticket.show_time or result["show_time"],
                id
            ))

            booked = cursor.fetchall()

            booked_seats = []

            for row in booked:
                booked_seats.extend(json.loads(row["seat_number"]))

            duplicate = set(ticket.seat_number).intersection(set(booked_seats))

            if duplicate:
                raise HTTPException(
                    status_code=400,
                    detail=f"Seat(s) already booked: {list(duplicate)}"
                )

            total_price = len(ticket.seat_number) * price

        else:
            ticket.seat_number = json.loads(result["seat_number"])
            total_price = result["ticket_price"]

        sql = """
        UPDATE bookings
        SET customer_name = %s,
            customer_contact = %s,
            movie_name = %s,
            theatre_name = %s,
            show_date = %s,
            show_time = %s,
            seat_number = %s,
            ticket_price = %s
        WHERE id = %s
        """
        values = (
            ticket.customer_name or result["customer_name"],
            ticket.customer_contact or result["customer_contact"],
            ticket.movie_name or result["movie_name"],
            ticket.theatre_name or result["theatre_name"],
            ticket.show_date or result["show_date"],
            ticket.show_time or result["show_time"],
            json.dumps(ticket.seat_number),
            total_price,
            id
        )

        cursor.execute(sql, values)
        mydb.commit()

        return {
            "message": "Ticket updated successfully",
            "seats": ticket.seat_number,
            "total_price": total_price
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
#check ticket details
@app.get("/ticket_details/{id}")
def get_ticket_details(id: int):
    try:
        sql = "SELECT * FROM bookings WHERE id = %s"
        cursor.execute(sql, (id,))
        result = cursor.fetchone()

        if result:
            result["seat_number"] = json.loads(result["seat_number"])
            return result
        else:
            raise HTTPException(status_code=404, detail="Booking not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

#check payment status
@app.get("/payment_status/{id}")
def get_payment_status(id: int):
    try:
        sql = "SELECT payment_status FROM bookings WHERE id = %s"
        cursor.execute(sql, (id,))
        result = cursor.fetchone()

        if result:
            return {"payment_status": result["payment_status"]}
        else:
            raise HTTPException(status_code=404, detail="Booking not found")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

#check reservation status
@app.get("/reservation_status/{id}")
def get_reservation_status(id: int):
    try:
        sql = "SELECT reservation_status FROM bookings WHERE id = %s"
        cursor.execute(sql, (id,))
        result = cursor.fetchone()

        if result:
            return {"reservation_status": result["reservation_status"]}
        else:
            raise HTTPException(status_code=404,detail="Booking not found")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

#Cancellation of ticket
@app.delete("/cancel/{id}")
def cancel_ticket(id: int):
    try:
        sql = "SELECT * FROM bookings WHERE id = %s"
        cursor.execute(sql, (id,))
        result = cursor.fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Booking not found")

        sql = "DELETE FROM bookings WHERE id = %s"
        cursor.execute(sql, (id,))
        mydb.commit()

        return {"message": "Ticket cancelled successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
   
    

@app.put("/update/{id}")
def update_ticket(id: int, ticket: Ticket):
    try:
        sql = "SELECT * FROM bookings WHERE id = %s"
        cursor.execute(sql, (id,))
        result = cursor.fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Booking not found")

        price = 333

        if not set(ticket.seat_number).issubset(set(all_seats)):
            raise HTTPException(status_code=400, detail="Invalid seat number(s)")

        sql = """
        SELECT seat_number
        FROM bookings
        WHERE movie_name=%s
        AND theatre_name=%s
        AND show_date=%s
        AND show_time=%s
        AND id != %s
        """

        cursor.execute(sql, (
            ticket.movie_name,
            ticket.theatre_name,
            ticket.show_date,
            ticket.show_time,
            id
        ))

        booked = cursor.fetchall()

        booked_seats = []

        for row in booked:
            booked_seats.extend(json.loads(row["seat_number"]))

        duplicate = set(ticket.seat_number).intersection(set(booked_seats))

        if duplicate:
            raise HTTPException(
                status_code=400,
                detail=f"Seat(s) already booked: {list(duplicate)}"
            )

        total_price = len(ticket.seat_number) * price
        sql = """
        UPDATE bookings
        SET customer_name = %s,
            customer_contact = %s,
            movie_name = %s,
            theatre_name = %s,
            show_date = %s,
            show_time = %s,
            seat_number = %s,
            ticket_price = %s
        WHERE id = %s
        """
        values = (
            ticket.customer_name,
            ticket.customer_contact,
            ticket.movie_name,
            ticket.theatre_name,
            ticket.show_date,
            ticket.show_time,
            json.dumps(ticket.seat_number),
            total_price,
            id
        )

        cursor.execute(sql, values)
        mydb.commit()

        return {
            "message": "Ticket updated successfully",
            "seats": ticket.seat_number,
            "total_price": total_price
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
