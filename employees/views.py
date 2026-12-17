from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Employee
from .serializers import EmployeeSerializer
from rest_framework import status
from django.db.models import Q
from decimal import Decimal,InvalidOperation
from rest_framework.permissions import IsAuthenticated


@api_view(['GET','POST'])
@permission_classes([IsAuthenticated])
def employee_list(request):
    #GET API
    if request.method=='GET':
        employees=Employee.objects.all()

        #search by name or email
        search=request.GET.get('search') #get the search parameter from url
        if search:
            employees=employees.filter(
                Q(name__icontains=search)|Q(email__icontains=search)
                #name__icontains search for matching tet without considering uppercase or lowercase
                #Q object allows complex database query
            )
        #filter by department
        department=request.GET.get('department') 
        if department:
            employees=employees.filter(
                department__iexact=department
                #iexact :-matches the complete departement without case sensitivity
            )

        #filter by minimum salary
        min_salary=request.GET.get('min_salary')
        if min_salary:
            try:
                employees =employees.filter(
                salary__gte=Decimal(min_salary)
                #gte greater then equale to
            )
            except InvalidOperation:
             return Response(
                 {"error":"Invalid minimum salary"},
                 status=status.HTTP_400_BAD_REQUEST
             )
            
        #filter by  maximum salary
        max_salary=request.GET.get('max_salary')
        if max_salary:
            try:
                employees=employees.filter(
                    salary_lte=Decimal(max_salary)
                    #lte less than equale to
                    #gt greater than 
                    #lt lessthan
                )
                
            except InvalidOperation:
             return Response(
                {"error":"Invalid maximum slary"},
                status=status.HTTP_400_BAD_REQUEST
            )    
          

        serializer=EmployeeSerializer(
        employees,
        many=True
    )
        return Response(serializer.data)
     #POST API
    elif request.method=='POST':
        serializer=EmployeeSerializer(
            data=request.data          #contains data set by frontend or postman
        ) 
        if serializer.is_valid():   #validate data  
            #checks the submited data follows the serializer rules like 
            # valid name email format 
            # requierd field must be provided 
            #  email must be unique 

            serializer.save()  #craete new employee record in database
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED #return a success responce
                )
        return Response(
            serializer.data,
            status=status.HTTP_400_BAD_REQUEST #return a failiuer responce
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def employee_datail(request, pk): #recieves the employee id
    try:
        employee=Employee.objects.get(id=pk)#fetch employee
    except Employee.DoesNotExist:            #resolve if model dosent exits
        return Response(
            {"error":"Employee not found"}, #return responce if not found
            status=status.HTTP_404_NOT_FOUND

        )
    serializer=EmployeeSerializer(employee)# notice that we dont use many=True beacuase we serilize only one employee
    return Response(serializer.data)

# Create your views here.
#PUT PATCH
@api_view(['PUT','PATCH'])
@permission_classes([IsAuthenticated])
def employee_update(request,pk):
    try:
        employee=Employee.objects.get(id=pk) #serach for the record with matching id

    except Employee.DoesNotExist:
        return Response(
            {"error":"Employee not fount"},   #return error massege if record doesn't exists
            status=status.HTTP_404_NOT_FOUND

        )
    partial=request.method=='PATCH'  #if the request ==PATCH partial becomes TRUE and if the request=='PUT then partial becomes false
 
    serializer=EmployeeSerializer( #update serializer
        employee,                   #employee in a existing record in database record
        data=request.data,          #request.data contains the new information
        partial=partial             #partial=True allows updating selected feilds only
    )
    if serializer.is_valid():       #chack for validation
        serializer.save()            #if information isvalid then it saves to database records
        return Response(serializer.data) #return data
    return Response(
        serializer.errors,               #return error
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def employee_delete(request, pk):
    try:
        employee=Employee.objects.get(id=pk) #seraching id for deleting records
    except Employee.DoesNotExist:            #handling error if record not exists
        return Response(
            {"error":"Employee not found"},
            status=status.HTTP_404_NOT_FOUND #return error if record does not exists
        )
    employee.delete() #delete the record with matching id
    return Response(
        {"message":"Employee deleted successfully"},
        status=status.HTTP_200_OK             #returns the success massege
    )

from django.contrib.auth.models import User

@api_view(['POST'])
def register_user(request):
    username=request.data.get('username')
    email=request.data.get('email')
    password=request.data.get('password')

    if not username or not email or not password:
        return Response(
            {"error":"All fields are required"},
            status=status.HTTP_400_BAD_REQUEST
        )
    if User.objects.filter(username=username).exists():
        return Response(
            {"error":"Username allready exists"},
            status=status.HTTP_400_BAD_REQUEST
        )
    user=User.objects.create_user( #used create user for password hashing
        username=username,
        email=email,
        password=password
    )
    return Response(
        {
        "message":"user registered successfully"
        },
        status=status.HTTP_201_CREATED
    )


from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

@api_view(["POST"])
def login_user(request):
    username=request.data.get('username')
    password=request.data.get('password')

    user=authenticate( #check the user is authenticated or not
    username=username,
    password=password
    )
    if user  is not None:
        refresh=RefreshToken.for_user(user)#refreshToken used to obtain new access token
        return Response(
            {"message":"Login successful",
            "refresh":str(refresh),
            "access":str(refresh.access_token) #access token used to access protected api
        })
    return Response(
        {"error":"Invalid username or password"},
        status=status.HTTP_401_UNAUTHORIZED
    )


